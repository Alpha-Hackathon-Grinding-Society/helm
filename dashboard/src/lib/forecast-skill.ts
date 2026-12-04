type Comparison = { n: number; meanDiffBps: number; ci95Bps: [number, number]; verdict: string };
export type Significance = { results: Record<string, Comparison>; allLower: boolean };

/**
 * The one sentence the site may say about forecast skill, from the committed significance test
 * (scripts/forecast-significance.py). The README, the submission and JUDGES.md say the same
 * sentence; the claims guard checks them.
 */
export function forecastSkillSentence(significance: Significance | null): string | null {
  if (!significance) return null;
  const results = Object.values(significance.results);
  if (results.length === 0) return null;
  const n = results[0].n;
  if (results.some((r) => r.verdict === "higher")) {
    return `higher error than a simple baseline on ${n} live forecasts`;
  }
  if (significance.allLower) {
    const worst = results.reduce((a, b) => (b.ci95Bps[1] > a.ci95Bps[1] ? b : a));
    return `lower error than both baselines (mean difference ${worst.meanDiffBps} bps, 95% CI [${worst.ci95Bps[0]}, ${worst.ci95Bps[1]}], n=${n})`;
  }
  return `comparable to simple baselines on ${n} live forecasts; the difference is not statistically significant`;
}
