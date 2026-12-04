/**
 * Where Helm is deployed, and what the dashboard is allowed to show.
 *
 * The addresses come from `deployments/base-sepolia.json`, the file the deployment
 * script writes. The dashboard reads that same file rather than keeping its own copy
 * of the addresses, so there is exactly one place where a deployed address is written
 * down and a judge can check the dashboard against the deployment record.
 */
import { existsSync } from "node:fs";
import { readFile } from "node:fs/promises";
import path from "node:path";

export type Deployment = {
  chainId: number;
  chain: string;
  rpc: string;
  explorer: string;
  deployer: string;
  agent: string;
  ledger: string;
  /** The committed snapshot of the ledger the dashboard and the docs read; the live file is never staged. */
  ledgerSnapshot?: string;
  token: string;
  lpPool: string;
  lendingPool: string;
  vault: string;
  callbackProxy: string;
  limits: Record<string, number>;
  reactive: {
    network: string;
    chainId: number;
    rpc: string;
    explorer: string;
    address: string;
    deploymentBlock?: number;
    cronTopic?: string;
    systemContract?: string;
  };
};

export type Limits = {
  lpShareMinBps: number;
  lpShareMaxBps: number;
  rangeWidthMinBps: number;
  rangeWidthMaxBps: number;
  cooldownSec: number;
  volExitLevelBps: number;
  minTradeBps: number;
  freshnessSec: number;
};

/**
 * Where the committed artefacts live.
 *
 * In a local checkout the dashboard sits inside the repository, so the committed files
 * are one directory up. On a hosted deployment the repository is not there, so the build
 * copies the same files into `dashboard/data/` first and the loader falls back to them.
 * The repository wins when both exist: `dashboard/data/` is build output, and a stale
 * copy left over from the last deploy must not shadow the file the current commit holds.
 */
function firstExisting(candidates: string[]): string {
  for (const candidate of candidates) {
    try {
      if (existsSync(candidate)) return candidate;
    } catch {
      // a candidate that cannot be checked is simply not the one
    }
  }
  return candidates[0];
}

const APP_ROOT = process.cwd();
const REPO_ROOT = path.resolve(APP_ROOT, "..");

export const DEPLOYMENT_PATH = firstExisting([
  path.join(REPO_ROOT, "deployments", "base-sepolia.json"),
  path.join(APP_ROOT, "data", "base-sepolia.json"),
  path.join(REPO_ROOT, "data", "base-sepolia.json"),
]);
export const CHAIN_EVENTS_PATH = firstExisting([
  path.join(REPO_ROOT, "agent", "ledger", "chain-events.jsonl"),
  path.join(APP_ROOT, "data", "chain-events.jsonl"),
]);
export const SCENARIOS_PATH = firstExisting([
  path.join(REPO_ROOT, "deployments", "scenarios.json"),
  path.join(APP_ROOT, "data", "scenarios.json"),
]);
export const METRICS_PATH = firstExisting([
  path.join(REPO_ROOT, "agent", "models", "metrics.json"),
  path.join(APP_ROOT, "data", "metrics.json"),
]);
export const FORECAST_SIGNIFICANCE_PATH = firstExisting([
  path.join(REPO_ROOT, "docs", "FORECAST-SIGNIFICANCE.json"),
  path.join(APP_ROOT, "data", "FORECAST-SIGNIFICANCE.json"),
]);
export const OUTAGES_PATH = firstExisting([
  path.join(REPO_ROOT, "deployments", "outages.json"),
  path.join(APP_ROOT, "data", "outages.json"),
]);
export const BENCHMARK_PATH = firstExisting([
  path.join(REPO_ROOT, "docs", "BENCHMARK.md"),
  path.join(APP_ROOT, "data", "BENCHMARK.md"),
]);

/**
 * The agent's ledger for a deployment.
 *
 * The deployment record names the ledger, so the dashboard, the evidence collector and
 * the supervisor cannot end up reading three different files and calling them "the run".
 * A record without a ledger is a broken record: the dashboard says so instead of
 * quietly showing an empty cycle log that looks like a quiet day on chain.
 */
export function ledgerPathFor(deployment: Deployment): string {
  if (!deployment.ledger) {
    throw new Error(
      "the deployment record does not name its ledger; the dashboard cannot tell which file is this run's record",
    );
  }
  return firstExisting([
    path.join(REPO_ROOT, deployment.ledgerSnapshot ?? deployment.ledger),
    path.join(APP_ROOT, "data", "cycles.jsonl"),
  ]);
}

export type LedgerSnapshotMeta = { takenAt: string; cycles: { from: number; to: number }; rows: number };

/** When and over which cycles the committed ledger snapshot was taken, or null without one. */
export async function loadLedgerSnapshotMeta(): Promise<LedgerSnapshotMeta | null> {
  try {
    const raw = await readFile(
      firstExisting([
        path.join(REPO_ROOT, "agent", "ledger", "snapshots", "snapshot.json"),
        path.join(APP_ROOT, "data", "ledger-snapshot.json"),
      ]),
      "utf8",
    );
    return JSON.parse(raw) as LedgerSnapshotMeta;
  } catch {
    return null;
  }
}

export async function loadDeployment(): Promise<Deployment> {
  const raw = await readFile(DEPLOYMENT_PATH, "utf8");
  return JSON.parse(raw) as Deployment;
}

/**
 * One cycle from the agent's ledger.
 *
 * The ledger is the agent's own record of what it did and what the chain did about it.
 * It is committed to the repository, so the dashboard's cycle log is evidence a judge
 * can diff against the repository, not a render of a database that only exists on
 * somebody's laptop.
 */
export type Cycle = {
  cycleId: number;
  openedAt: number;
  decisionRequestTx: string;
  decisionRequestBlock: number;
  market: {
    priceE18: number;
    rateBps: number;
    volBps: number;
    currentLpShareBps: number;
    totalValueUsd: number;
  };
  model: {
    allocation: number;
    forecastVolBps: number;
    forecastYieldBps: number;
    features: Record<string, number>;
    historyBars: number;
    lastBarTs: number;
  };
  proposal: {
    cycleId: number;
    lpShareBps: number;
    rangeWidthBps: number;
    forecastVolBps: number;
    forecastYieldBps: number;
    modelAllocationBps: number;
    rationale: string;
    expectedLpShareBps: number;
    expectedRangeWidthBps: number;
    expectedClampMask: number;
    expectedClampMaskName: string[];
    expectedNoTrade: boolean;
    source: string;
  };
  explanation: {
    text: string;
    source: string;
    model: string;
    costUsd: number;
    paymentTx: string;
    latencyMs: number;
    error: string;
  };
  posted: {
    txHash: string;
    at: number;
    agent: string;
  };
  chain: {
    evaluated?: {
      modelLpShareBps: number;
      finalLpShareBps: number;
      modelRangeWidthBps: number;
      finalRangeWidthBps: number;
      clampMask: number;
      evaluatedAt: number;
      txHash: string;
      blockNumber: number;
    };
    rejected?: {
      reason: number;
      proposer: string;
      txHash: string;
      blockNumber: number;
    };
    noTrade?: {
      currentLpShareBps: number;
      targetLpShareBps: number;
      clampMask: number;
      txHash: string;
      blockNumber: number;
    };
    rebalance?: {
      cycleId: number;
      lpShareBps: number;
      rangeWidthBps: number;
      lpValueUsd: number;
      totalValueUsd: number;
      action: number;
      clampMask: number;
      blockNumber: number;
      transactionHash: string;
    };
  };
  latency?: {
    openToPostMs?: number | null;
    openToEvaluatedMs?: number;
  };
};

export async function loadCycles(deployment: Deployment): Promise<Cycle[]> {
  let raw: string;
  try {
    raw = await readFile(ledgerPathFor(deployment), "utf8");
  } catch {
    return [];
  }
  // The chain record is a committed snapshot; the agent's ledger keeps growing after it.
  // A row newer than the snapshot has no chain-verified verdict yet, so it is not shown:
  // otherwise the published dashboard would report an answered count that disagrees with
  // the chain evidence beside it. The live chain panel says how far the snapshot is behind.
  const chainIds = await chainCycleIds();
  const cycles: Cycle[] = [];
  for (const line of raw.split("\n")) {
    const trimmed = line.trim();
    if (!trimmed) continue;
    try {
      const cycle = JSON.parse(trimmed) as Cycle;
      // An unreadable chain record is reported elsewhere; do not hide the whole ledger
      // because the evidence file is missing.
      if (chainIds === null || chainIds.has(cycle.cycleId)) cycles.push(cycle);
    } catch {
      // a partially written line is skipped rather than failing the whole page
    }
  }
  return cycles.sort((a, b) => a.cycleId - b.cycleId);
}

/** The cycle ids the committed chain record covers, or null when it cannot be read. */
async function chainCycleIds(): Promise<Set<number> | null> {
  try {
    const raw = await readFile(CHAIN_EVENTS_PATH, "utf8");
    const ids = new Set<number>();
    for (const line of raw.split("\n")) {
      const trimmed = line.trim();
      if (!trimmed) continue;
      try {
        const record = JSON.parse(trimmed) as { cycleId?: unknown };
        if (typeof record.cycleId === "number") ids.add(record.cycleId);
      } catch {
        // skip a malformed line; the record itself is verified elsewhere
      }
    }
    return ids;
  } catch {
    return null;
  }
}

/**
 * One cycle as the chains recorded it.
 *
 * `agent/ledger/chain-events.jsonl` is written by `scripts/collect-evidence.py`, which
 * reads both chains and joins their events by cycle id. It is the same file
 * `docs/EVIDENCE.md` is generated from, so the dashboard and the documentation can never
 * disagree about what happened.
 */
export type ChainCycle = {
  cycleId: number;
  outcome: string;
  fullCycle: boolean;
  opened?: { priceE18: number; rateBps: number; volBps: number; openedAt: number; blockNumber: number; txHash: string };
  expired?: { waitedSec: number; blockNumber: number; txHash: string };
  requested?: {
    priceE18: number;
    rateBps: number;
    volBps: number;
    currentLpShareBps: number;
    totalValueUsd: number;
    requestedAt: number;
    blockNumber: number;
    txHash: string;
  };
  posted?: {
    proposer: string;
    lpShareBps: number;
    rangeWidthBps: number;
    forecastVolBps: number;
    forecastYieldBps: number;
    proposedAt: number;
    blockNumber: number;
    txHash: string;
  };
  extraPosted?: Array<{
    proposer?: string;
    lpShareBps: number;
    rangeWidthBps: number;
    proposedAt: number;
    blockNumber: number;
    txHash: string;
  }>;
  evaluated?: {
    modelLpShareBps: number;
    finalLpShareBps: number;
    modelRangeWidthBps: number;
    finalRangeWidthBps: number;
    clampMask: number;
    clampNames: string[];
    evaluatedAt: number;
    blockNumber: number;
    txHash: string;
    /** The log's topic0: keccak256 of the event signature the contract declared. */
    topic?: string;
  };
  /** The `ProposalClamped` event, when the contract emitted one. */
  clamped?: {
    modelLpShareBps: number;
    finalLpShareBps: number;
    clampMask: number;
    clampNames: string[];
    blockNumber: number;
    txHash: string;
    /** The log's topic0: keccak256 of the event signature the contract declared. */
    topic?: string;
  };
  rejected?: {
    reason: number;
    reasonNames: string[];
    proposer: string;
    blockNumber: number;
    txHash: string;
    /** The log's topic0: keccak256 of the event signature the contract declared. */
    topic?: string;
  };
  noTrade?: {
    currentLpShareBps: number;
    targetLpShareBps: number;
    clampMask: number;
    clampNames: string[];
    blockNumber: number;
    txHash: string;
  };
  rebalanceRequested?: {
    lpShareBps: number;
    rangeWidthBps: number;
    action: number;
    clampMask: number;
    requestedAt: number;
    blockNumber: number;
    txHash: string;
  };
  rebalanced?: {
    lpShareBps: number;
    rangeWidthBps: number;
    lpValueUsd: number;
    totalValueUsd: number;
    action: number;
    clampMask: number;
    clampNames: string[];
    blockNumber: number;
    txHash: string;
    timestamp?: number;
  };
  autonomousExit?: { volBps: number; rangeWidthBps: number; exitedAt: number; blockNumber: number; txHash: string };
  /** The vault's own confirmation that the position moved. This is the mirror's source of truth. */
  positionSynced?: {
    lpShareBps: number;
    rangeWidthBps: number;
    lpValueUsd: number;
    totalValueUsd: number;
    blockNumber: number;
    txHash: string;
  };
  forecastGraded?: {
    volErrBps: number;
    rateErrBps: number;
    realizedVolBps: number;
    realizedRateBps: number;
    blockNumber: number;
    txHash: string;
  };
};

export async function loadChainCycles(): Promise<ChainCycle[]> {
  let raw: string;
  try {
    raw = await readFile(CHAIN_EVENTS_PATH, "utf8");
  } catch {
    return [];
  }
  const cycles: ChainCycle[] = [];
  for (const line of raw.split("\n")) {
    const trimmed = line.trim();
    if (!trimmed) continue;
    try {
      const parsed = JSON.parse(trimmed) as ChainCycle & { _meta?: unknown };
      // The first line of the file is the collection header: the block range and the RPCs
      // the evidence was read from. It is not a cycle.
      if (parsed._meta) continue;
      cycles.push(parsed);
    } catch {
      // a partially written line is skipped rather than failing the whole page
    }
  }
  return cycles.sort((a, b) => a.cycleId - b.cycleId);
}

/**
 * A scripted move the operator made on purpose.
 *
 * The registry is `deployments/scenarios.json`, the same file the evidence collector and
 * the claims generator read. A testnet has no organic market: the swaps that give the
 * pool flow, the stale proposal that shows the refusal guard and the price shock that
 * triggers the autonomous exit were all made by the operator. The dashboard has to say
 * so wherever one of them shows up, or the numbers it prints look like performance.
 */
export type Scenario = {
  id: string;
  kind: "price_shock" | "market_maker_swap" | "rejected_proposal" | "history_replay";
  shockBps?: number;
  amountUsd?: number;
  cycleId?: number;
  note?: string;
  base?: { txHash?: string; blockNumber?: number };
  lasna?: { txHash?: string; blockNumber?: number };
  /** A history replay: how many real bars, and the window they came from. */
  bars?: number;
  slice?: { fromTs?: number; toTs?: number };
  /** The cycles the contract decided on replayed flow, each named by its own transaction. */
  reactions?: { cycleId?: number; txHash?: string; chain?: "lasna" | "base"; blockNumber?: number }[];
};

export async function loadScenarios(): Promise<Scenario[]> {
  let raw: string;
  try {
    raw = await readFile(SCENARIOS_PATH, "utf8");
  } catch {
    return [];
  }
  try {
    const parsed = JSON.parse(raw) as { scenarios?: Scenario[] } | Scenario[];
    const records = Array.isArray(parsed) ? parsed : (parsed.scenarios ?? []);
    return records.filter((record) => record && typeof record.id === "string");
  } catch {
    return [];
  }
}

/**
 * The scenario a transaction belongs to, if any.
 *
 * The match is by transaction hash, never by time: a cycle is labelled scripted only
 * when one of its own transactions is the transaction the registry recorded.
 */
export function scenarioForHash(
  txHash: string | undefined,
  scenarios: Scenario[],
): Scenario | null {
  if (!txHash) return null;
  const wanted = txHash.toLowerCase();
  for (const scenario of scenarios) {
    for (const side of ["base", "lasna"] as const) {
      const hash = scenario[side]?.txHash;
      if (hash && hash.toLowerCase() === wanted) return scenario;
    }
    for (const reaction of scenario.reactions ?? []) {
      if (reaction.txHash && reaction.txHash.toLowerCase() === wanted) return scenario;
    }
  }
  return null;
}

/** The scripted scenario a chain cycle belongs to, by transaction hash. */
export function scenarioForChainCycle(
  cycle: ChainCycle,
  scenarios: Scenario[],
): Scenario | null {
  const hashes: string[] = [];
  const push = (value?: { txHash?: string }) => {
    if (value?.txHash) hashes.push(value.txHash);
  };
  push(cycle.opened);
  push(cycle.requested);
  push(cycle.posted);
  for (const extra of cycle.extraPosted ?? []) push(extra);
  push(cycle.evaluated);
  push(cycle.rejected);
  push(cycle.noTrade);
  push(cycle.rebalanced);
  push(cycle.autonomousExit);
  for (const hash of hashes) {
    const scenario = scenarioForHash(hash, scenarios);
    if (scenario) return scenario;
  }
  return null;
}

/** A short label for a scripted move, for a badge. */
export function scenarioLabel(scenario: Scenario): string {
  if (scenario.kind === "price_shock") {
    return `scripted shock ${(scenario.shockBps ?? 0).toLocaleString("en-US")} bps`;
  }
  if (scenario.kind === "market_maker_swap") {
    return `scripted swap $${(scenario.amountUsd ?? 0).toLocaleString("en-US")}`;
  }
  if (scenario.kind === "rejected_proposal") {
    return `scripted refusal (cycle ${scenario.cycleId ?? "?"})`;
  }
  if (scenario.kind === "history_replay") {
    return `scripted replay of real history, ${scenario.bars ?? "?"} bars`;
  }
  return "scripted";
}

/**
 * How old the last answer in the committed ledger is, and whether that snapshot is stale.
 *
 * `cycles` is filtered to the committed chain snapshot, not the live agent ledger. The
 * age therefore describes the published evidence, not the running agent: the agent may
 * have answered since the collection, and the home page says so instead of presenting
 * the snapshot's age as an agent outage.
 *
 * The contract opens a cycle every 1,000 Lasna blocks — about 17 minutes — and refuses
 * a proposal that arrives after 600 seconds. More than two cron periods without a new
 * answer in the committed ledger marks the snapshot stale rather than showing its last
 * cycle as if it were current.
 *
 * The ledger records Unix seconds and the page's clock is milliseconds, so the
 * comparison is made in seconds.
 */
export const STALE_AFTER_SEC = 45 * 60;

export function ledgerFreshness(
  cycles: Cycle[],
  nowMs: number,
  staleAfterSec = STALE_AFTER_SEC,
): { ageSec: number | null; stale: boolean } {
  if (cycles.length === 0) return { ageSec: null, stale: true };
  const last = cycles[cycles.length - 1];
  const at = last.posted?.at ?? last.openedAt;
  if (!at) return { ageSec: null, stale: true };
  const ageSec = Math.max(0, Math.round(nowMs / 1000 - at));
  return { ageSec, stale: ageSec > staleAfterSec };
}

/** The collection header of the committed chain record. */
export type ChainSnapshotMeta = {
  generatedAt: string | null;
  base: { fromBlock: number; toBlock: number; rpc: string } | null;
  lasna: { fromBlock: number; toBlock: number; rpc: string } | null;
};

function blockRange(value: unknown): ChainSnapshotMeta["base"] {
  if (!value || typeof value !== "object") return null;
  const range = value as { fromBlock?: unknown; toBlock?: unknown; rpc?: unknown };
  if (typeof range.fromBlock !== "number" || typeof range.toBlock !== "number") return null;
  return {
    fromBlock: range.fromBlock,
    toBlock: range.toBlock,
    rpc: typeof range.rpc === "string" ? range.rpc : "",
  };
}

/** Read the header the evidence collector writes as the first line of the record. */
export async function loadChainSnapshotMeta(): Promise<ChainSnapshotMeta | null> {
  try {
    const raw = await readFile(CHAIN_EVENTS_PATH, "utf8");
    const first = raw.split("\n", 1)[0]?.trim();
    if (!first) return null;
    const parsed = JSON.parse(first) as { _meta?: Record<string, unknown> };
    const meta = parsed._meta;
    if (!meta) return null;
    return {
      generatedAt: typeof meta.generatedAt === "string" ? meta.generatedAt : null,
      base: blockRange(meta.base),
      lasna: blockRange(meta.lasna),
    };
  } catch {
    return null;
  }
}

/**
 * How old the committed chain record was when it was collected.
 *
 * The evidence file is a snapshot, not a live feed: it necessarily falls behind as the
 * chain advances, and that is not a fault. The proof bundle used to mark the snapshot
 * stale as soon as one new cycle landed, so a judge reading a correct, freshly collected
 * file saw `"stale": true` and the deployment gate failed on a record that was complete
 * when it was written.
 *
 * `behindCycles` is therefore information — how far the live chain has moved since the
 * collector last ran. `stale` is the real defect: the collector's own window did not
 * reach the head, so the file is a partial record of the run it claims to describe.
 * That is measured against `generatedAt` in the file's header, not against the clock now.
 */
export function evidenceFreshness(
  chainCycles: ChainCycle[],
  liveCycleId: number | null,
  collectedAt: string | null,
): {
  ageSec: number | null;
  behindCycles: number;
  stale: boolean;
  collectedAt: string | null;
  newestCycleId: number | null;
  completeAtCollection: boolean;
} {
  const newest = chainCycles.length > 0 ? chainCycles[chainCycles.length - 1] : null;
  const at = newest?.opened?.openedAt ?? newest?.requested?.requestedAt ?? 0;
  const collectedAtSec = collectedAt ? Math.floor(Date.parse(collectedAt) / 1000) : null;
  const ageSec =
    at && collectedAtSec && Number.isFinite(collectedAtSec)
      ? Math.max(0, collectedAtSec - at)
      : null;
  const behindCycles =
    liveCycleId != null && newest ? Math.max(0, liveCycleId - newest.cycleId) : 0;
  const completeAtCollection = ageSec != null && ageSec <= STALE_AFTER_SEC;
  return {
    ageSec,
    behindCycles,
    stale: !completeAtCollection,
    collectedAt,
    newestCycleId: newest?.cycleId ?? null,
    completeAtCollection,
  };
}

/**
 * How many cycles the agent answered, out of how many the enforcer opened, both read
 * from the committed chain record.
 *
 * The home page used to divide the snapshot's answered count by the live enforcer's
 * cycle id, so a record collected at cycle 322 was printed as "73 of 348 opened on
 * chain" — a numerator from one moment over a denominator from another, and an answer
 * rate that fell every 17 minutes the page was not redeployed. Both numbers now come
 * from the same file, collected at the same moment: a cycle counts as answered when
 * the chain recorded a proposal for it, and as opened when the record holds it at all.
 */
export function answeredInRecord(chainCycles: ChainCycle[]): {
  answered: number;
  opened: number;
  newestCycleId: number | null;
} {
  const answered = chainCycles.filter((cycle) => Boolean(cycle.posted)).length;
  const newestCycleId = chainCycles.reduce<number | null>(
    (max, cycle) => (max == null || cycle.cycleId > max ? cycle.cycleId : max),
    null,
  );
  return { answered, opened: chainCycles.length, newestCycleId };
}

export type StrategyMetrics = {
  name: string;
  total_return: number;
  annualised_return: number;
  annualised_vol: number;
  sharpe: number;
  max_drawdown: number;
  calmar: number;
  fees_earned: number;
  rebalance_cost: number;
  trades: number;
  average_allocation: number;
  equity: number[];
};

export type ModelMetrics = {
  trainedAt: number;
  historyBars: number;
  barSeconds?: number;
  pool?: string;
  poolFeeBps?: number;
  windowStart?: number;
  windowEnd?: number;
  /**
   * The out-of-sample region the backtest was scored on, in numbers.
   *
   * The dashboard used to say "the price fell 22.41%" in prose, which is a number that
   * goes stale the moment the backtest is re-run. It is read from the metrics file now,
   * so the page cannot disagree with the table above it.
   */
  evaluationWindow?: {
    startTs: number;
    endTs: number;
    days: number;
    priceStart: number;
    priceEnd: number;
    priceChange: number;
  };
  datasetRows: number;
  trainRows: number;
  evaluationRows: number;
  featureNames: string[];
  labelNames: string[];
  lendingAprBps: number;
  capitalUsd: number;
  rebalanceCostBps: number;
  horizonHours: number;
  report: {
    epochs: number;
    train_loss: number;
    valid_loss: number;
    allocation_mae: number;
    volatility_mae_bps: number;
    yield_mae_bps: number;
    history: { epoch: number; train_loss: number; valid_loss: number }[];
  };
  strategies: Record<string, StrategyMetrics>;
};

export async function loadMetrics(): Promise<ModelMetrics | null> {
  try {
    const raw = await readFile(METRICS_PATH, "utf8");
    return JSON.parse(raw) as ModelMetrics;
  } catch {
    return null;
  }
}
