/**
 * Ask Helm's deployed enforcer, in an in-process fork of Lasna's latest block, what it does
 * with the visitor's limits and sample proposal. Shared by /try and /api/try.
 *
 * Everything in `outcome` is read off the contract's own events. The only interpretation
 * here is naming: clamp bits and refusal reasons are decoded with the same tables the rest
 * of the dashboard uses, and each fired rule is matched to the real cycle on /policy where
 * the same rule fired on chain.
 */
import type { Deployment } from "./deployment";
import { latestBlock, runEnforcer, type DecodedEvent } from "./enforcer-evm.ts";
import { clampNames, rejectNames } from "./clamps.ts";
import type { TryInput } from "./try-input.ts";
import rulesFired from "./rules-fired.json" with { type: "json" };

export type RuleEvidence = (typeof rulesFired.rules)[number];

export type TryAnswer = {
  ok: true;
  block: { number: number; timestamp: number };
  cycleId: number;
  events: DecodedEvent[];
  outcome:
    | { kind: "refused"; reasons: string[] }
    | { kind: "judged"; modelLpShareBps: number; finalLpShareBps: number; finalRangeWidthBps: number; flags: string[]; moves: boolean };
  evidence: Array<{ flag: string; rule: RuleEvidence | null }>;
  enforcer: { address: string; chainId: number; explorer: string };
  elapsedMs: number;
  reads: number;
};

export type TryFailure = { ok: false; error: string; timedOut?: boolean; fallback?: RuleEvidence };

/** The hard ceiling on one run. Past it the visitor gets a real cycle, not a spinner. */
export const TRY_DEADLINE_MS = 8_000;

/**
 * The real cycle to show when no verdict came back in time: the refusal if the visitor
 * asked for a late proposal, otherwise the clamp. Both are on chain and listed on /policy.
 */
export function fallbackRule(input: TryInput): RuleEvidence {
  const flag = input.late ? "STALE" : "LP_ABOVE_MAX";
  const rule = rulesFired.rules.find((candidate) => candidate.flag === flag);
  if (!rule) throw new Error(`rules-fired.json has no ${flag} rule`);
  return rule;
}

/** `askEnforcer` with a hard deadline. The run is not cancelled, only no longer awaited. */
export async function askEnforcerWithin(
  deployment: Deployment,
  input: TryInput,
  deadlineMs: number = TRY_DEADLINE_MS,
  ask: typeof askEnforcer = askEnforcer,
): Promise<TryAnswer | TryFailure> {
  let timer: ReturnType<typeof setTimeout> | undefined;
  const deadline = new Promise<TryFailure>((resolve) => {
    timer = setTimeout(
      () =>
        resolve({
          ok: false,
          timedOut: true,
          error: `Lasna did not answer within ${Math.round(deadlineMs / 1000)} s, so there is no verdict to show`,
          fallback: fallbackRule(input),
        }),
      deadlineMs,
    );
  });
  try {
    return await Promise.race([ask(deployment, input), deadline]);
  } finally {
    clearTimeout(timer);
  }
}

export async function askEnforcer(deployment: Deployment, input: TryInput): Promise<TryAnswer | TryFailure> {
  const started = performance.now();
  const rpc = deployment.reactive.rpc;
  const enforcer = deployment.reactive.address;
  try {
    const latest = await latestBlock(rpc, enforcer);
    const cycleId = latest.cycleId + 1;
    const answer = await runEnforcer({
      rpc,
      enforcer,
      vault: deployment.vault,
      originChainId: deployment.chainId,
      block: latest.block,
      cycleId,
      openCycle: {
        cycleId,
        requestedAt: input.late ? latest.block.timestamp - latest.freshnessSec - 1 : latest.block.timestamp,
      },
      limits: input.limits,
      proposal: input.proposal,
    });
    if (answer.reverted) return { ok: false, error: `the contract reverted: ${answer.reverted}` };

    const rejected = answer.events.find((event) => event.name === "ProposalRejected");
    const evaluated = answer.events.find((event) => event.name === "ProposalEvaluated");
    let outcome: TryAnswer["outcome"];
    let flags: string[];
    if (rejected) {
      flags = rejectNames(Number(rejected.args.reason));
      outcome = { kind: "refused", reasons: flags };
    } else if (evaluated) {
      flags = clampNames(Number(evaluated.args.clampMask));
      outcome = {
        kind: "judged",
        modelLpShareBps: Number(evaluated.args.modelLpShareBps),
        finalLpShareBps: Number(evaluated.args.finalLpShareBps),
        finalRangeWidthBps: Number(evaluated.args.finalRangeWidthBps),
        flags,
        moves: answer.events.some((event) => event.name === "RebalanceRequested"),
      };
    } else {
      return { ok: false, error: "the contract emitted no verdict" };
    }
    return {
      ok: true,
      block: answer.block,
      cycleId,
      events: answer.events,
      outcome,
      evidence: flags.map((flag) => ({ flag, rule: rulesFired.rules.find((rule) => rule.flag === flag) ?? null })),
      enforcer: { address: enforcer, chainId: deployment.reactive.chainId, explorer: deployment.reactive.explorer },
      elapsedMs: Math.round(performance.now() - started),
      reads: answer.reads,
    };
  } catch (error) {
    const message = error instanceof Error ? error.message : String(error);
    // No RPC URL or key material is ever in these messages: the RPC is public and named in
    // the deployment record, but keep the text short and free of request bodies.
    return { ok: false, error: `Lasna could not be read just now (${message.slice(0, 120)})` };
  }
}
