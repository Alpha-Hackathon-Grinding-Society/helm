/**
 * How many forecasts the enforcer graded (`ForecastGraded`) in the committed chain record, up to
 * the ledger snapshot's last cycle. The README, VERIFY and the claims registry quote this number;
 * the live contract's running count keeps growing after the snapshot and is shown beside it,
 * labelled as live, never in its place.
 */
export function gradedInRecord(
  chainCycles: ReadonlyArray<{ cycleId: number; forecastGraded?: unknown }>,
  upToCycle?: number | null,
): number {
  return chainCycles.filter(
    (cycle) => cycle.forecastGraded && (upToCycle == null || cycle.cycleId <= upToCycle),
  ).length;
}
