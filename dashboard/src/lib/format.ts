/**
 * Formatting helpers that carry no React, so they can be unit-tested directly.
 *
 * `timeLabel` lives here rather than in `bits.tsx` because it had a unit bug that only
 * showed up in the browser: the agent's ledger and the chain events record Unix
 * **seconds**, while the page's own clock is in **milliseconds**. Rendering the seconds
 * as milliseconds put every timestamp in 1970, and the freshness check computed an age
 * of 1.8 billion seconds. A test that can call this function is worth more than a
 * comment that says be careful.
 */

/** A UTC timestamp, to the second. Accepts Unix seconds or milliseconds. */
export function timeLabel(value: number): string {
  if (!value) return "—";
  const ms = value < 1e11 ? value * 1000 : value;
  return new Date(ms).toISOString().replace("T", " ").slice(0, 19) + "Z";
}

export function pct(value: number, digits = 2): string {
  return `${(value * 100).toFixed(digits)}%`;
}

export function usd(value: number): string {
  return `$${value.toLocaleString("en-US", { maximumFractionDigits: 0 })}`;
}

export function bpsPct(value: number, digits = 2): string {
  return `${(value / 100).toFixed(digits)}%`;
}

/** A whole number with thousands separators, the one format every count on the site uses. */
export function count(value: number): string {
  return Math.round(value).toLocaleString("en-US");
}

/** Basis points as a count, e.g. "1,200 bps". */
export function bpsLabel(value: number): string {
  return `${count(value)} bps`;
}

/** A difference between two returns, in percentage points, not a percentage of either. */
export function points(value: number, digits = 2): string {
  return `${(value * 100).toFixed(digits)} percentage points`;
}
