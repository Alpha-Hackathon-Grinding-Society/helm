/**
 * Why a cycle went unanswered, from deployments/outages.json. Three kinds are kept apart so a
 * laptop going to sleep never reads like the agent deciding not to act:
 *   host     → "host gap (agent suspended)"
 *   declined → "agent chose not to act"
 *   error    → "agent error"
 * A missed cycle outside every recorded window is "undiagnosed", never guessed.
 */
export type OutageKind = "host" | "declined" | "error";
export type OutageWindow = { from: number; to: number; cause: string; kind: OutageKind };
export type MissedKind = OutageKind | "undiagnosed";

export const MISSED_LABEL: Record<MissedKind, string> = {
  host: "host gap (agent suspended)",
  declined: "agent chose not to act",
  error: "agent error",
  undiagnosed: "undiagnosed",
};

export function windowFor(cycleId: number, windows: OutageWindow[]): OutageWindow | null {
  return windows.find((w) => cycleId >= w.from && cycleId <= w.to) ?? null;
}

export function missedReason(cycleId: number, windows: OutageWindow[]): { kind: MissedKind; label: string; cause: string | null } {
  const w = windowFor(cycleId, windows);
  const kind: MissedKind = w ? w.kind : "undiagnosed";
  return { kind, label: MISSED_LABEL[kind], cause: w ? w.cause : null };
}

/** Missed cycles counted by kind. `missed` is the list of unanswered cycle ids. */
export function missedBreakdown(missed: number[], windows: OutageWindow[]): Record<MissedKind, number> {
  const out: Record<MissedKind, number> = { host: 0, declined: 0, error: 0, undiagnosed: 0 };
  for (const id of missed) out[missedReason(id, windows).kind] += 1;
  return out;
}
