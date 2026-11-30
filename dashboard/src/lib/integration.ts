/**
 * The integration block of the proof bundle.
 *
 * The question a judge actually asks about a cross-chain system is "does the contract do
 * real work, or is it bolted on?". The answer Helm gives is a join: one `cycleId`, an
 * origin request, an agent proposal, the contract's evaluation, and the callback that
 * moved the money. This module builds that join from the committed chain record.
 *
 * It is deliberately a pure function of the chain record, so it can be tested. The route
 * only reads the record and renders it; every rule about what counts as a complete loop
 * lives here, where a test can pin it.
 */
import { keccak256, toHex } from "viem";
import type { ChainCycle } from "./deployment";

/**
 * The topic a subscription matches is the hash of its signature, never a number typed by
 * hand. Deriving it means the list below cannot drift from the contract: change a
 * signature in `HelmReactive.sol` and this block would stop matching, which is exactly
 * the failure a reader should see.
 */
export function topic0(signature: string): string {
  return keccak256(toHex(signature));
}

/** The events the enforcer subscribes to, and what each one is for. */
export const SUBSCRIPTIONS: Array<{
  event: string;
  emitter: "lpPool" | "lendingPool" | "vault";
  purpose: string;
}> = [
  { event: "Swap(uint256,uint256,uint256)", emitter: "lpPool", purpose: "pool flow, which is the fee yield" },
  { event: "FeeRateUpdated(uint256)", emitter: "lpPool", purpose: "the pool's fee tier" },
  { event: "RateUpdated(uint256,uint256)", emitter: "lendingPool", purpose: "the lending rate" },
  {
    event: "ProposalPosted(address,uint256,uint256,uint256,uint256,uint256,uint256)",
    emitter: "vault",
    purpose: "the agent's proposal, which the contract then judges",
  },
  {
    event: "LimitsUpdated(uint256,uint256,uint256,uint256,uint256,uint256,uint256,uint256)",
    emitter: "vault",
    purpose: "mirror the owner's limits",
  },
  { event: "Paused(address,bool)", emitter: "vault", purpose: "mirror the pause switch" },
  { event: "AgentChanged(address,address)", emitter: "vault", purpose: "mirror the registered agent" },
  {
    event: "PositionSynced(uint256,uint256,uint256,uint256,uint256)",
    emitter: "vault",
    purpose: "confirm the position actually moved before the mirror follows",
  },
];

/** One cycle, joined across the two chains. */
export type IntegrationLeg = {
  cycleId: number;
  outcome: string;
  origin: { tx: string; block: number } | null;
  proposal: { tx: string; block: number; proposer: string } | null;
  evaluation: {
    tx: string;
    block: number;
    modelLpShareBps: number;
    finalLpShareBps: number;
    clampMask: number;
  } | null;
  rejection: { tx: string; block: number; reason: string } | null;
  callback: { tx: string; block: number; to: string } | null;
  confirmation: { tx: string; block: number } | null;
  noTrade: boolean;
  complete: boolean;
};

/**
 * Why a cycle is complete.
 *
 * A rejection is a complete loop too: the contract read the proposal, judged it and
 * refused it. Demanding an evaluation would mark that cycle as broken evidence, when the
 * refusal is the evidence. What is *not* allowed is a cycle that never reached the
 * contract, or a proposal from an address other than the registered agent.
 */
export function isCompleteLeg(cycle: ChainCycle, agent: string): boolean {
  const proposer = cycle.posted?.proposer?.toLowerCase() ?? null;
  const judged = Boolean(cycle.evaluated || cycle.rejected);
  return (
    Boolean(cycle.requested && cycle.posted) &&
    judged &&
    Boolean(cycle.rebalanced || cycle.noTrade || cycle.rejected) &&
    proposer === agent.toLowerCase()
  );
}

/** The join, for every complete cycle in the chain record. */
export function buildIntegrationLegs(chainCycles: ChainCycle[], agent: string): IntegrationLeg[] {
  return chainCycles
    .filter((cycle) => cycle.fullCycle)
    .map((cycle) => ({
      cycleId: cycle.cycleId,
      outcome: cycle.outcome,
      origin: cycle.requested
        ? { tx: cycle.requested.txHash, block: cycle.requested.blockNumber }
        : null,
      proposal: cycle.posted
        ? { tx: cycle.posted.txHash, block: cycle.posted.blockNumber, proposer: cycle.posted.proposer }
        : null,
      evaluation: cycle.evaluated
        ? {
            tx: cycle.evaluated.txHash,
            block: cycle.evaluated.blockNumber,
            modelLpShareBps: cycle.evaluated.modelLpShareBps,
            finalLpShareBps: cycle.evaluated.finalLpShareBps,
            clampMask: cycle.evaluated.clampMask,
          }
        : null,
      rejection: cycle.rejected
        ? {
            tx: cycle.rejected.txHash,
            block: cycle.rejected.blockNumber,
            reason: cycle.rejected.reasonNames?.join("|") ?? String(cycle.rejected.reason),
          }
        : null,
      callback: cycle.rebalanced
        ? { tx: cycle.rebalanced.txHash, block: cycle.rebalanced.blockNumber, to: "" }
        : null,
      confirmation: cycle.positionSynced
        ? { tx: cycle.positionSynced.txHash, block: cycle.positionSynced.blockNumber }
        : null,
      noTrade: Boolean(cycle.noTrade),
      complete: isCompleteLeg(cycle, agent),
    }));
}

/** The subscriptions, with the emitter address resolved from the deployment record. */
export function buildSubscriptions(deployment: {
  lpPool: string;
  lendingPool: string;
  vault: string;
  reactive: { cronTopic?: string; systemContract?: string };
}): Array<{ event: string; topic0: string; emitter: string; purpose: string }> {
  return [
    ...SUBSCRIPTIONS.map((subscription) => ({
      event: subscription.event,
      topic0: topic0(subscription.event),
      emitter: deployment[subscription.emitter],
      purpose: subscription.purpose,
    })),
    {
      event: "cron tick",
      topic0: deployment.reactive.cronTopic ?? "",
      emitter: deployment.reactive.systemContract ?? "",
      purpose: "opens a cycle; the contract, not the agent, decides when",
    },
  ];
}
