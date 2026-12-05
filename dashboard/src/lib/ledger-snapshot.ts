/** "cycles 1–539, taken 21:27 UTC on 4 December 2026": the committed ledger snapshot, in words. */
export function ledgerSnapshotLabel(meta: { takenAt: string; cycles: { from: number; to: number } }): string {
  const at = new Date(meta.takenAt);
  const hhmm = at.toISOString().slice(11, 16);
  const day = at.toLocaleDateString("en-GB", { day: "numeric", month: "long", year: "numeric", timeZone: "UTC" });
  return `cycles ${meta.cycles.from}–${meta.cycles.to}, taken ${hhmm} UTC on ${day}`;
}

/**
 * The informational line both pages show: which committed record they read, and where the chain
 * is now. The record is a snapshot by design, so its age is stated, not flagged as a fault.
 */
export function committedRecordNote(
  meta: { takenAt: string; cycles: { from: number; to: number } },
  liveCycleId: number | null,
): string {
  const at = new Date(meta.takenAt);
  const hhmm = at.toISOString().slice(11, 16);
  const day = at.toLocaleDateString("en-GB", { day: "numeric", month: "long", year: "numeric", timeZone: "UTC" });
  const head = `Showing the committed record to cycle ${meta.cycles.to}, taken at ${hhmm} UTC on ${day}.`;
  return liveCycleId != null ? `${head} The chain is at cycle ${liveCycleId}.` : head;
}

/**
 * The file a published page reads its cycle rows from: the committed snapshot when there is one,
 * otherwise the agent's ledger. Pages that tell a reader where to check the rows name this file,
 * because the live ledger keeps growing on the host and is not what the page shows.
 */
export function publishedLedger(deployment: { ledger?: string; ledgerSnapshot?: string }): string | undefined {
  return deployment.ledgerSnapshot ?? deployment.ledger;
}
