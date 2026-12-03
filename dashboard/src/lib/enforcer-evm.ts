/**
 * Run Helm's deployed enforcer bytecode, fetched live from Lasna, in an in-process EVM.
 *
 * The enforcer has no view function that applies its rules: the clamp lives in an internal
 * function reached only through `react()`, which only the Reactive system contract may
 * call, and the verdict comes out as events. So this module forks the chain in memory:
 * it loads the enforcer's code and storage from a Lasna block, writes the visitor's limits
 * into the `limits` storage slots, opens a cycle for the proposal, and calls `react()` as
 * the system contract with a `ProposalPosted` log. What comes back is the contract's own
 * events, decoded with the contract's own ABI.
 *
 * Nothing is signed or sent. The only network calls are JSON-RPC reads
 * (`eth_getStorageAt`, `eth_getCode`, `eth_getBalance`, `eth_getTransactionCount`,
 * `eth_getBlockByNumber`) against the Lasna RPC named in the deployment record.
 *
 * There is no copy of the rule here. Every number in a result is computed by the
 * deployed bytecode.
 */
import { createEVM } from "@ethereumjs/evm";
import { SimpleStateManager } from "@ethereumjs/statemanager";
import { createCustomCommon, Mainnet } from "@ethereumjs/common";
import { Address, createAccount, createAddressFromString } from "@ethereumjs/util";
import {
  bytesToHex,
  decodeEventLog,
  encodeAbiParameters,
  encodeFunctionData,
  hexToBytes,
  keccak256,
  numberToHex,
  pad,
  toBytes,
  type Abi,
  type Hex,
} from "viem";
import abiFile from "./helm-reactive-abi.json" with { type: "json" };

const ABI = abiFile.abi as Abi;

/** Storage slots of HelmReactive, from `forge inspect HelmReactive storageLayout`. */
export const SLOT = {
  agent: 5n,
  limits: 9n, // 9..16: lpMin, lpMax, rangeMin, rangeMax, cooldown, volExit, minTrade, freshness
  cycleId: 30n,
  pendingCycleId: 31n,
  pendingRequestedAt: 32n,
  currentLpShareBps: 34n,
  executedCycles: 37n,
  last: 50n,
} as const;

/** The Reactive system contract: `react()`'s only allowed caller, and where debt is read. */
export const SYSTEM_CONTRACT = "0x8888888888888888888888888888888888888888";
const TOPIC_PROPOSAL = keccak256(toBytes("ProposalPosted(address,uint256,uint256,uint256,uint256,uint256,uint256)"));
const GAS_LIMIT = 30_000_000n;
const RPC_TIMEOUT_MS = 4_000;

export type EnvelopeInput = {
  lpShareMinBps: number;
  lpShareMaxBps: number;
  rangeWidthMinBps: number;
  rangeWidthMaxBps: number;
  volExitLevelBps: number;
  minTradeBps: number;
};

export type ProposalInput = { lpShareBps: number; rangeWidthBps: number };

export type DecodedEvent = { name: string; args: Record<string, string | number | boolean> };

export type EnforcerAnswer = {
  block: { number: number; timestamp: number };
  cycleId: number;
  events: DecodedEvent[];
  reverted: string | null;
  /** Number of storage slots and code blobs read from Lasna for this answer. */
  reads: number;
  elapsedMs: number;
};

/* ----------------------------------------------------------------------------------------- */
/*                                       JSON-RPC                                             */
/* ----------------------------------------------------------------------------------------- */

type RpcRequest = { method: string; params: unknown[] };

/**
 * Answers for block-pinned reads. State at a fixed block never changes, so these are safe
 * to reuse across requests for as long as the function instance lives. Reads at "latest"
 * are never cached here.
 */
const pinnedCache = new Map<string, unknown>();
const PINNED_CACHE_MAX = 20_000;

export function cacheKey(request: RpcRequest): string | null {
  // Code at an address cannot change since Cancun (SELFDESTRUCT no longer removes it), so
  // the enforcer's bytecode is fetched from Lasna once per function instance, not once per
  // block. Everything else stays pinned to the block it was read at.
  if (request.method === "eth_getCode") return `eth_getCode:${String(request.params[0]).toLowerCase()}`;
  const tag = request.params[request.params.length - 1];
  if (typeof tag !== "string" || !tag.startsWith("0x")) return null;
  return `${request.method}:${JSON.stringify(request.params).toLowerCase()}`;
}

async function rpcBatch(url: string, requests: RpcRequest[]): Promise<unknown[]> {
  const out = new Array<unknown>(requests.length);
  const misses: number[] = [];
  requests.forEach((request, index) => {
    const k = cacheKey(request);
    if (k && pinnedCache.has(k)) out[index] = pinnedCache.get(k);
    else misses.push(index);
  });
  if (misses.length) {
    const fetched = await rpcSend(url, misses.map((index) => requests[index]));
    misses.forEach((index, i) => {
      out[index] = fetched[i];
      const k = cacheKey(requests[index]);
      if (k) {
        if (pinnedCache.size >= PINNED_CACHE_MAX) pinnedCache.clear();
        pinnedCache.set(k, fetched[i]);
      }
    });
  }
  return out;
}

async function rpcSend(url: string, requests: RpcRequest[]): Promise<unknown[]> {
  if (requests.length === 0) return [];
  const body = requests.map((request, id) => ({ jsonrpc: "2.0", id, ...request }));
  let lastError: unknown;
  for (let attempt = 0; attempt < 2; attempt += 1) {
    try {
      const response = await fetch(url, {
        method: "POST",
        headers: { "content-type": "application/json" },
        body: JSON.stringify(body),
        signal: AbortSignal.timeout(RPC_TIMEOUT_MS),
        cache: "no-store",
      });
      if (!response.ok) throw new Error(`Lasna RPC answered HTTP ${response.status}`);
      const payload = (await response.json()) as Array<{ id: number; result?: unknown; error?: { message: string } }>;
      if (!Array.isArray(payload)) throw new Error("Lasna RPC did not answer the batch");
      const out = new Array(requests.length);
      for (const item of payload) {
        if (item.error) throw new Error(`Lasna RPC: ${item.error.message}`);
        out[item.id] = item.result;
      }
      if (out.some((value) => value === undefined)) throw new Error("Lasna RPC dropped part of the batch");
      return out;
    } catch (error) {
      lastError = error;
    }
  }
  throw lastError instanceof Error ? lastError : new Error(String(lastError));
}

/* ----------------------------------------------------------------------------------------- */
/*                                  A state manager forked from Lasna                         */
/* ----------------------------------------------------------------------------------------- */

const slotHex = (slot: bigint): Hex => pad(numberToHex(slot), { size: 32 });
const key = (address: string, slot: Hex) => `${address.toLowerCase()}:${slot.toLowerCase()}`;

/** Slots other runs found they needed beyond the fixed layout, fetched up front next time. */
const learnedSlots = new Set<string>();

/**
 * `SimpleStateManager` that loads any account, code or storage slot it has not seen from
 * Lasna at one pinned block, and serves writes made during the run from memory.
 */
class LasnaForkStateManager extends SimpleStateManager {
  readonly loaded = new Set<string>();
  reads = 0;
  readonly rpc: string;
  readonly blockTag: Hex;

  constructor(rpc: string, blockTag: Hex) {
    super();
    this.rpc = rpc;
    this.blockTag = blockTag;
  }

  async preload(addresses: string[], slots: Array<[string, Hex]>, overrides: Array<[string, Hex, Hex]>) {
    const requests: RpcRequest[] = [];
    for (const address of addresses) {
      requests.push({ method: "eth_getCode", params: [address, this.blockTag] });
      requests.push({ method: "eth_getBalance", params: [address, this.blockTag] });
      requests.push({ method: "eth_getTransactionCount", params: [address, this.blockTag] });
    }
    for (const [address, slot] of slots) {
      requests.push({ method: "eth_getStorageAt", params: [address, slot, this.blockTag] });
    }
    const results = await rpcBatch(this.rpc, requests);
    this.reads += requests.length;
    let i = 0;
    for (const address of addresses) {
      const code = results[i++] as Hex;
      const balance = BigInt(results[i++] as Hex);
      const nonce = BigInt(results[i++] as Hex);
      await this.seedAccount(address, code, balance, nonce);
    }
    for (const [address, slot] of slots) {
      await this.seedStorage(address, slot, results[i++] as Hex);
    }
    for (const [address, slot, value] of overrides) {
      await this.seedStorage(address, slot, value);
    }
  }

  private async seedAccount(address: string, code: Hex, balance: bigint, nonce: bigint) {
    const target = createAddressFromString(address);
    this.loaded.add(`account:${address.toLowerCase()}`);
    await super.putAccount(target, createAccount({ balance, nonce }));
    if (code && code !== "0x") await super.putCode(target, hexToBytes(code));
  }

  private async seedStorage(address: string, slot: Hex, value: Hex) {
    this.loaded.add(key(address, slot));
    const bytes = hexToBytes(pad(value, { size: 32 }));
    await super.putStorage(createAddressFromString(address), hexToBytes(slot), stripLeadingZeros(bytes));
  }

  private async ensureAccount(address: Address) {
    const id = address.toString().toLowerCase();
    if (this.loaded.has(`account:${id}`)) return;
    const [code, balance, nonce] = await rpcBatch(this.rpc, [
      { method: "eth_getCode", params: [id, this.blockTag] },
      { method: "eth_getBalance", params: [id, this.blockTag] },
      { method: "eth_getTransactionCount", params: [id, this.blockTag] },
    ]);
    this.reads += 3;
    await this.seedAccount(id, code as Hex, BigInt(balance as Hex), BigInt(nonce as Hex));
  }

  override async getAccount(address: Address) {
    await this.ensureAccount(address);
    return super.getAccount(address);
  }

  override async getCode(address: Address) {
    await this.ensureAccount(address);
    return super.getCode(address);
  }

  override async getCodeSize(address: Address) {
    await this.ensureAccount(address);
    return super.getCodeSize(address);
  }

  override async getStorage(address: Address, slotBytes: Uint8Array) {
    const id = address.toString().toLowerCase();
    const slot = bytesToHex(slotBytes.length === 32 ? slotBytes : pad(slotBytes, { size: 32 }));
    const k = key(id, slot);
    if (!this.loaded.has(k)) {
      const [value] = await rpcBatch(this.rpc, [{ method: "eth_getStorageAt", params: [id, slot, this.blockTag] }]);
      this.reads += 1;
      learnedSlots.add(k);
      await this.seedStorage(id, slot, value as Hex);
    }
    return super.getStorage(address, slotBytes);
  }

  override async putStorage(address: Address, slotBytes: Uint8Array, value: Uint8Array) {
    const slot = bytesToHex(slotBytes.length === 32 ? slotBytes : pad(slotBytes, { size: 32 }));
    this.loaded.add(key(address.toString(), slot));
    return super.putStorage(address, slotBytes, value);
  }

  override async putAccount(address: Address, account?: Parameters<SimpleStateManager["putAccount"]>[1]) {
    this.loaded.add(`account:${address.toString().toLowerCase()}`);
    return super.putAccount(address, account);
  }

  override async putCode(address: Address, value: Uint8Array) {
    this.loaded.add(`account:${address.toString().toLowerCase()}`);
    return super.putCode(address, value);
  }

  override shallowCopy(): never {
    throw new Error("not supported");
  }
}

function stripLeadingZeros(bytes: Uint8Array): Uint8Array {
  let i = 0;
  while (i < bytes.length && bytes[i] === 0) i += 1;
  return bytes.slice(i);
}

/* ----------------------------------------------------------------------------------------- */
/*                                          The run                                           */
/* ----------------------------------------------------------------------------------------- */

const word = (value: bigint | number): Hex => pad(numberToHex(BigInt(value)), { size: 32 });

export type RunOptions = {
  rpc: string;
  enforcer: string;
  /** The vault on Base Sepolia, the origin of ProposalPosted. */
  vault: string;
  originChainId: number;
  /** The Lasna block whose state the run starts from. */
  block: { number: number; timestamp: number };
  proposal: ProposalInput & { forecastVolBps?: number; forecastYieldBps?: number; proposedAt?: number };
  /** The proposer; defaults to the agent the enforcer has registered. */
  proposer?: string;
  /** Write these limits into the enforcer's `limits` slots before the run. */
  limits?: EnvelopeInput;
  /**
   * Open a fresh cycle for the proposal (pendingCycleId = cycleId + 1, requested now).
   * Without it, the run answers the cycle that was actually pending at that block.
   */
  openCycle?: { cycleId: number; requestedAt?: number } | null;
  cycleId: number;
};

export async function runEnforcer(options: RunOptions): Promise<EnforcerAnswer> {
  const started = performance.now();
  const blockTag = numberToHex(options.block.number);
  const state = new LasnaForkStateManager(options.rpc, blockTag);
  const enforcer = options.enforcer.toLowerCase();

  const fixedSlots: Array<[string, Hex]> = [];
  for (let slot = 0n; slot <= SLOT.last; slot += 1n) fixedSlots.push([enforcer, slotHex(slot)]);
  const executedSlot = keccak256(encodeAbiParameters([{ type: "uint256" }, { type: "uint256" }], [BigInt(options.cycleId), SLOT.executedCycles]));
  fixedSlots.push([enforcer, executedSlot]);
  const learned: Array<[string, Hex]> = [...learnedSlots]
    .map((entry) => entry.split(":") as [string, Hex])
    .filter(([address, slot]) => !(address === enforcer && fixedSlots.some(([, s]) => s === slot)));

  const overrides: Array<[string, Hex, Hex]> = [];
  if (options.limits) {
    const l = options.limits;
    // cooldown (13) and freshness (16) keep the deployed values: they gate timing, not the clamp.
    overrides.push([enforcer, slotHex(SLOT.limits + 0n), word(l.lpShareMinBps)]);
    overrides.push([enforcer, slotHex(SLOT.limits + 1n), word(l.lpShareMaxBps)]);
    overrides.push([enforcer, slotHex(SLOT.limits + 2n), word(l.rangeWidthMinBps)]);
    overrides.push([enforcer, slotHex(SLOT.limits + 3n), word(l.rangeWidthMaxBps)]);
    overrides.push([enforcer, slotHex(SLOT.limits + 5n), word(l.volExitLevelBps)]);
    overrides.push([enforcer, slotHex(SLOT.limits + 6n), word(l.minTradeBps)]);
  }
  if (options.openCycle) {
    overrides.push([enforcer, slotHex(SLOT.pendingCycleId), word(options.openCycle.cycleId)]);
    overrides.push([enforcer, slotHex(SLOT.pendingRequestedAt), word(options.openCycle.requestedAt ?? options.block.timestamp)]);
  }

  await state.preload([enforcer, SYSTEM_CONTRACT.toLowerCase()], [...fixedSlots, ...learned], overrides);

  const agentWord = await state.getStorage(createAddressFromString(enforcer), hexToBytes(slotHex(SLOT.agent)));
  const proposer = (options.proposer ?? `0x${bytesToHex(pad(agentWord, { size: 32 })).slice(26)}`).toLowerCase();

  const common = createCustomCommon({ chainId: 5318007 }, Mainnet, { hardfork: "cancun" });
  const evm = await createEVM({ common, stateManager: state });

  const p = options.proposal;
  const logData = encodeAbiParameters(
    [{ type: "uint256" }, { type: "uint256" }, { type: "uint256" }, { type: "uint256" }, { type: "uint256" }],
    [
      BigInt(p.lpShareBps),
      BigInt(p.rangeWidthBps),
      BigInt(p.forecastVolBps ?? 0),
      BigInt(p.forecastYieldBps ?? 0),
      BigInt(p.proposedAt ?? options.block.timestamp),
    ],
  );
  const data = encodeFunctionData({
    abi: ABI,
    functionName: "react",
    args: [
      {
        chainId: BigInt(options.originChainId),
        contractAddress: options.vault,
        topic0: BigInt(TOPIC_PROPOSAL),
        topic1: BigInt(proposer),
        topic2: BigInt(options.cycleId),
        topic3: 0n,
        data: logData,
        blockNumber: 0n,
        opCode: 0n,
        blockHash: 0n,
        txHash: 0n,
        logIndex: 0n,
      },
    ],
  });

  const result = await evm.runCall({
    caller: createAddressFromString(SYSTEM_CONTRACT),
    to: createAddressFromString(enforcer),
    data: hexToBytes(data),
    gasLimit: GAS_LIMIT,
    gasPrice: 0n,
    block: {
      header: {
        number: BigInt(options.block.number),
        coinbase: createAddressFromString("0x0000000000000000000000000000000000000000"),
        timestamp: BigInt(options.block.timestamp),
        difficulty: 0n,
        prevRandao: new Uint8Array(32),
        gasLimit: GAS_LIMIT,
        baseFeePerGas: 0n,
        getBlobGasPrice: () => 0n,
      },
    },
  });

  const events: DecodedEvent[] = [];
  for (const [address, topics, payload] of result.execResult.logs ?? []) {
    if (bytesToHex(address).toLowerCase() !== enforcer) continue;
    try {
      const decoded = decodeEventLog({
        abi: ABI,
        topics: topics.map((topic) => bytesToHex(topic)) as [Hex, ...Hex[]],
        data: bytesToHex(payload),
      });
      const args: Record<string, string | number | boolean> = {};
      for (const [name, value] of Object.entries((decoded.args ?? {}) as Record<string, unknown>)) {
        args[name] = typeof value === "bigint" ? (value <= BigInt(Number.MAX_SAFE_INTEGER) ? Number(value) : value.toString()) : (value as string | boolean);
      }
      events.push({ name: String(decoded.eventName), args });
    } catch {
      events.push({ name: "unknown", args: { topic0: bytesToHex(topics[0]) } });
    }
  }

  const error = result.execResult.exceptionError;
  return {
    block: options.block,
    cycleId: options.cycleId,
    events,
    reverted: error ? `${error.error}${result.execResult.returnValue?.length ? ` ${bytesToHex(result.execResult.returnValue)}` : ""}` : null,
    reads: state.reads,
    elapsedMs: Math.round(performance.now() - started),
  };
}

/* ----------------------------------------------------------------------------------------- */
/*                                    Latest block, cached                                    */
/* ----------------------------------------------------------------------------------------- */

let latestCache: { at: number; block: { number: number; timestamp: number }; cycleId: number; freshnessSec: number } | null = null;
const LATEST_TTL_MS = 15_000;

/** The latest Lasna block and the enforcer's cycle counter, cached briefly across visitors. */
export async function latestBlock(rpc: string, enforcer: string) {
  if (latestCache && Date.now() - latestCache.at < LATEST_TTL_MS) return latestCache;
  const [block, cycleWord, freshnessWord] = (await rpcBatch(rpc, [
    { method: "eth_getBlockByNumber", params: ["latest", false] },
    { method: "eth_getStorageAt", params: [enforcer, slotHex(SLOT.cycleId), "latest"] },
    { method: "eth_getStorageAt", params: [enforcer, slotHex(SLOT.limits + 7n), "latest"] },
  ])) as [{ number: Hex; timestamp: Hex }, Hex, Hex];
  latestCache = {
    at: Date.now(),
    block: { number: Number(BigInt(block.number)), timestamp: Number(BigInt(block.timestamp)) },
    cycleId: Number(BigInt(cycleWord)),
    freshnessSec: Number(BigInt(freshnessWord)),
  };
  return latestCache;
}
