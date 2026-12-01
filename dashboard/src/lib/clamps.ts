/**
 * The contract's own bit flags, decoded in the browser.
 *
 * `HelmTypes.sol` packs every rule the enforcer applied into one byte, and `HelmReject`
 * packs the reason a proposal was thrown away into one byte. Both are bit *flags*, not a
 * sequence, so the positions matter:
 *
 *   bit 0  LP_ABOVE_MAX       bit 3  RANGE_BELOW_MIN
 *   bit 1  LP_BELOW_MIN       bit 4  VOLATILITY_EXIT
 *   bit 2  RANGE_ABOVE_MAX    bit 5  ECONOMIC_VETO
 *                             bit 6  NO_TRADE
 *
 * The dashboard shows the names the chain published, not the agent's guess, so a judge
 * reading the page sees the same thing the transaction says.
 */

export const CLAMP_BITS: Array<[number, string]> = [
  [1 << 0, "LP_ABOVE_MAX"],
  [1 << 1, "LP_BELOW_MIN"],
  [1 << 2, "RANGE_ABOVE_MAX"],
  [1 << 3, "RANGE_BELOW_MIN"],
  [1 << 4, "VOLATILITY_EXIT"],
  [1 << 5, "ECONOMIC_VETO"],
  [1 << 6, "NO_TRADE"],
];

export const REJECT_BITS: Array<[number, string]> = [
  [1 << 0, "UNKNOWN_AGENT"],
  [1 << 1, "CYCLE_MISMATCH"],
  [1 << 2, "STALE"],
  [1 << 3, "NO_LIMITS"],
  [1 << 4, "PAUSED"],
  [1 << 5, "REPLAY"],
  [1 << 6, "BAD_INPUT"],
];

/** The names of every clamp bit set in `mask`. */
export function clampNames(mask: number | null | undefined): string[] {
  if (!mask) return [];
  return CLAMP_BITS.filter(([bit]) => (mask & bit) !== 0).map(([, name]) => name);
}

/**
 * The topic0 of every verdict event, which is `keccak256` of the signature the
 * contract declared.
 *
 * The explorer Helm uses (Reactscan) does not know this contract's ABI, so it prints the
 * raw topic0 of our logs instead of their names. A judge who opens the transaction sees
 * an unnamed log and cannot tell which one is the clamp. Publishing the topic next to the
 * name closes that gap: the judge can match the log on the explorer by topic0 and confirm
 * it is the `ProposalClamped` the contract declared.
 *
 * The values are checked against the contract's source by the Python test suite
 * (`agent/tests/test_event_topics.py`), which computes them with the same keccak the
 * chain uses. If a signature changes, that test fails and these constants have to change
 * with it.
 */
export const EVENT_TOPICS = {
  ProposalClamped:
    "0xf98f1b25a566c31c4bf111456d8ecc7553b83ece41c7d259dee45cb3fea4fb70",
  ProposalEvaluated:
    "0xbf74832b26a68f7e3b9ed9c7eed420fe5a97b4782415532fb628573f6e725233",
  ProposalRejected:
    "0xa1f0ce68671237f5a5b62b47bbf84e8a634c6a126041bf4949675548515d41b0",
} as const;

export type VerdictEventName = keyof typeof EVENT_TOPICS;

/** The topic0 a chain record carries, if it carries one. */
function topicOf(record: unknown): string | undefined {
  if (!record || typeof record !== "object" || !("topic" in record)) return undefined;
  const topic = (record as { topic?: unknown }).topic;
  return typeof topic === "string" ? topic : undefined;
}

/**
 * The contract event that carried the verdict for one cycle.
 *
 * A judge's question is "which on-chain event says this?", and the answer differs per
 * outcome: `ProposalRejected` when the contract refused to judge the proposal at all,
 * `ProposalClamped` when it judged it and moved the number inside the envelope,
 * `ProposalEvaluated` when the number was already inside. The events are named here
 * exactly as `HelmReactive.sol` declares them, so the label on the page can be matched
 * against the contract source and against the transaction's logs.
 *
 * When the record carries the log's topic0, the name is only returned if that topic is
 * the one the declared signature hashes to. A record with a topic that does not match is
 * reported as no event rather than as a confident wrong name.
 */
export function verdictEventName(chain: {
  rejected?: unknown;
  clamped?: unknown;
  evaluated?: { clampMask?: number } | null;
}): VerdictEventName | null {
  const matches = (name: VerdictEventName, topic?: string) =>
    !topic || topic.toLowerCase() === EVENT_TOPICS[name];

  if (chain.rejected) {
    return matches("ProposalRejected", topicOf(chain.rejected)) ? "ProposalRejected" : null;
  }
  if (chain.clamped) {
    return matches("ProposalClamped", topicOf(chain.clamped)) ? "ProposalClamped" : null;
  }
  if (chain.evaluated) {
    // The contract emits `ProposalClamped` in the same transaction whenever the mask is
    // non-zero, so the event name is derivable from the evaluated record alone.
    if (chain.evaluated.clampMask) {
      return matches("ProposalClamped", topicOf(chain.evaluated)) ? "ProposalClamped" : null;
    }
    return matches("ProposalEvaluated", topicOf(chain.evaluated)) ? "ProposalEvaluated" : null;
  }
  return null;
}

/** The topic0 the chain published for the verdict event, if the record carries one. */
export function verdictTopic(chain: {
  rejected?: unknown;
  clamped?: unknown;
  evaluated?: unknown;
}): string | null {
  return topicOf(chain.clamped) ?? topicOf(chain.rejected) ?? topicOf(chain.evaluated) ?? null;
}

/** The names of every reject flag set in `reason`. */
export function rejectNames(reason: number | null | undefined): string[] {
  if (!reason) return [];
  const known = REJECT_BITS.filter(([bit]) => (reason & bit) !== 0).map(([, name]) => name);
  const unknownBits = reason & ~REJECT_BITS.reduce((acc, [bit]) => acc | bit, 0);
  if (unknownBits) known.push(`UNKNOWN_${unknownBits}`);
  return known;
}
