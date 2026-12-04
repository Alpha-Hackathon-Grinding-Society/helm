/**
 * Is the agent answering? Read from the chain, never from the agent's own report.
 *
 * The enforcer opens a cycle about every 17 minutes and the vault takes a proposal for at
 * most 10 minutes after that. One unanswered cycle can be an honest skip (a stale-history
 * refusal); two in a row mean the agent is not there. So the agent is "down" when no
 * `ProposalPosted` has landed on the vault for AGENT_DOWN_AFTER_MIN minutes.
 */
export const AGENT_DOWN_AFTER_MIN = 45;

export type AgentHealth = {
  status: "answering" | "down";
  /** The cycle of the last proposal found, or null when none landed inside the window. */
  lastCycleId: number | null;
  /** Unix seconds of the block that carried it. */
  lastAnsweredAt: number | null;
  /** Whole minutes since then; null when nothing landed inside the window. */
  minutesSince: number | null;
  thresholdMin: number;
};

export function agentHealth(
  last: { cycleId: number; at: number } | null,
  nowSec: number,
  thresholdMin: number = AGENT_DOWN_AFTER_MIN,
): AgentHealth {
  if (!last) {
    return { status: "down", lastCycleId: null, lastAnsweredAt: null, minutesSince: null, thresholdMin };
  }
  const minutesSince = Math.max(0, Math.floor((nowSec - last.at) / 60));
  return {
    status: minutesSince >= thresholdMin ? "down" : "answering",
    lastCycleId: last.cycleId,
    lastAnsweredAt: last.at,
    minutesSince,
    thresholdMin,
  };
}

/** The top bar's words for it. */
export function agentHealthText(health: AgentHealth): string {
  if (health.status === "answering") {
    return health.minutesSince === 0 ? "answered just now" : `answered ${health.minutesSince} min ago`;
  }
  return health.minutesSince === null
    ? `down · no answer in ${health.thresholdMin} min`
    : `down · no answer for ${health.minutesSince} min`;
}
