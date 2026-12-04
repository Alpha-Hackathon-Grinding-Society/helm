/** "cycles 1–539, taken 21:27 UTC on 4 December 2026": the committed ledger snapshot, in words. */
export function ledgerSnapshotLabel(meta: { takenAt: string; cycles: { from: number; to: number } }): string {
  const at = new Date(meta.takenAt);
  const hhmm = at.toISOString().slice(11, 16);
  const day = at.toLocaleDateString("en-GB", { day: "numeric", month: "long", year: "numeric", timeZone: "UTC" });
  return `cycles ${meta.cycles.from}–${meta.cycles.to}, taken ${hhmm} UTC on ${day}`;
}
