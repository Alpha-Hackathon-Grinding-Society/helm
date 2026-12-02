/**
 * What the contract actually did with a proposal.
 *
 * The rule this module exists to enforce: **only a number the chain emitted can be called
 * "enforced"**. The agent's ledger carries the model's *expected* values — its own guess at
 * what the verdict would be — and the pages used to fall back to those when the chain had
 * no evaluation event. That made a proposal the contract refused for being stale look like
 * a clamp: an enforced share of 0.00%, a range of 40.00%, and a clamp mask the chain never
 * emitted. The safety story is the thing this build is selling, so a refused proposal has
 * to look refused.
 *
 * Two records describe the same cycle: the collector's chain record
 * (`agent/ledger/chain-events.jsonl`), read off both chains, and the agent's ledger
 * (`agent/ledger/cycles-v2.jsonl`), written by the agent when it answered. The chain
 * record is the authority — it holds every proposal the contract judged, including one the
 * agent's own log missed. The agent's ledger is the fallback for cycles the collector has
 * not written yet.
 *
 * A rejection is only the cycle's verdict when the cycle was never judged. A second
 * proposal for a cycle that has already been spent is refused, but that cycle itself went
 * through: cycle 5 was clamped and turned into a no-trade, and *then* a duplicate
 * proposal for it was refused with `CYCLE_MISMATCH`. Rendering that cycle as "refused"
 * would be as wrong as rendering it as a clamp.
 */
import { clampNames, rejectNames } from "./clamps.ts";

export type VerdictRecord = {
  evaluated?: {
    modelLpShareBps?: number;
    finalLpShareBps?: number;
    modelRangeWidthBps?: number;
    finalRangeWidthBps?: number;
    clampMask?: number;
    txHash?: string;
  } | null;
  rejected?: { reason: number; reasonNames?: string[]; txHash?: string } | null;
  noTrade?: { currentLpShareBps?: number; targetLpShareBps?: number } | null;
  rebalance?: { lpShareBps?: number } | null;
};

export type Verdict = {
  /** The contract refused this proposal before judging it. Nothing was enforced. */
  refused: boolean;
  /** The contract judged the proposal: there is an evaluation event on chain. */
  judged: boolean;
  /** The LP share the chain enforced, or null when nothing was enforced. */
  enforcedLpShareBps: number | null;
  /** The range the chain enforced, or null when nothing was enforced. */
  enforcedRangeWidthBps: number | null;
  /** The clamp mask the chain emitted, or null when there was no evaluation. */
  clampMask: number | null;
  /** The names behind the clamp mask. */
  clampNames: string[];
  /** Why the contract refused, when it refused. */
  refusedNames: string[];
  /**
   * A refusal that is not this cycle's verdict: a duplicate or late proposal for a cycle
   * that had already been judged.
   */
  extraRefusalNames: string[];
  /**
   * The transaction that carried this cycle's verdict: the evaluation when the contract
   * judged the proposal, or the refusal when it never did. Null when the record has
   * neither. The `/cycles` card reads this, so a judged cycle links the transaction that
   * emitted its clamp rather than the agent's copy of the record, which may not carry it.
   */
  verdictTxHash: string | null;
};

export function resolveVerdict(
  chain: VerdictRecord | undefined,
  ledger: VerdictRecord | undefined,
): Verdict {
  const evaluated = chain?.evaluated ?? ledger?.evaluated ?? null;
  const rejected = chain?.rejected ?? ledger?.rejected ?? null;
  const noTrade = chain?.noTrade ?? ledger?.noTrade ?? null;
  const rebalance = chain?.rebalance ?? ledger?.rebalance ?? null;

  const refused = Boolean(rejected) && !evaluated;
  const refusedNames = rejected
    ? (rejected.reasonNames ?? rejectNames(rejected.reason))
    : [];

  return {
    refused,
    judged: Boolean(evaluated),
    enforcedLpShareBps: refused
      ? null
      : (evaluated?.finalLpShareBps ??
        rebalance?.lpShareBps ??
        noTrade?.targetLpShareBps ??
        null),
    enforcedRangeWidthBps: refused ? null : (evaluated?.finalRangeWidthBps ?? null),
    clampMask: refused ? null : (evaluated?.clampMask ?? null),
    clampNames: !refused && evaluated?.clampMask ? clampNames(evaluated.clampMask) : [],
    refusedNames: refused ? refusedNames : [],
    extraRefusalNames: refused ? [] : refusedNames,
    // The transaction that carried the cycle's verdict: the evaluation when the contract
    // judged the proposal, the refusal when it never did. The source is the same one that
    // decided the verdict above, so the card cannot link a refusal transaction next to an
    // enforced number, or an evaluation next to a refusal.
    verdictTxHash: evaluated
      ? (evaluated.txHash ?? null)
      : rejected
        ? (rejected.txHash ?? null)
        : null,
  };
}

export type VerdictOutcome = { label: string; kind: "ok" | "clamp" | "veto" | "plain" };

/**
 * The badge for a cycle. A refusal is a refusal, a clamp is a clamp, and a cycle the
 * contract judged without changing anything says so — the badge and the clamp count have
 * to agree, because a judge reads them together.
 */
export function verdictOutcome(verdict: Verdict, hasNoTrade: boolean): VerdictOutcome {
  if (verdict.refused) return { label: "rejected", kind: "veto" };
  if (hasNoTrade) return { label: "no trade", kind: "plain" };
  if (verdict.clampMask) return { label: "clamped", kind: "clamp" };
  if (verdict.judged) return { label: "executed", kind: "ok" };
  return { label: "posted", kind: "plain" };
}
