/**
 * Two defects from the unslop audit, pinned.
 *
 * 1. The home page's "Right now" panel broke "$126,833" into four lines: `.kv` sized its label
 *    column `auto`, so a long label took the width and the value column fell to one
 *    character. The label column is now bounded, so values keep their width.
 * 2. Counts appeared as "1112 ms" next to "9,860,720"; every count now goes through one
 *    formatter with thousands separators.
 */
import { strict as assert } from "node:assert";
import { readFileSync } from "node:fs";
import test from "node:test";

const { count, bpsLabel, points } = (await import("../src/lib/format.ts" as string)) as any;
const css = readFileSync(new URL("../src/app/globals.css", import.meta.url), "utf8");

test("the key-value grid bounds its label column, so values never collapse", () => {
  const rule = css.match(/\.kv\s*\{[^}]*\}/)?.[0] ?? "";
  const columns = rule.match(/grid-template-columns:\s*([^;]+);/)?.[1] ?? "";
  assert.ok(columns, "the .kv rule has no grid-template-columns");
  assert.doesNotMatch(columns, /\bauto\b/, `label column must not be auto: ${columns}`);
  assert.match(columns, /minmax\(0, 1fr\)$/, `value column must be able to shrink without overflowing: ${columns}`);
  const valueRule = css.match(/\.kv dd\s*\{[^}]*\}/)?.[0] ?? "";
  assert.doesNotMatch(valueRule, /word-break:\s*break-(all|word)/, "values must not break mid-number");
});

test("labels are sentence case, not uppercase with wide tracking", () => {
  for (const selector of [".eyebrow", ".stat-label", "th", ".kv dt"]) {
    const rule = css.match(new RegExp(`(^|\\n)${selector.replace(".", "\\.")}\\s*\\{[^}]*\\}`))?.[0] ?? "";
    assert.ok(rule, `${selector} rule missing`);
    assert.doesNotMatch(rule, /text-transform:\s*uppercase/, `${selector} is still uppercase`);
  }
});

test("counts use one format with thousands separators", () => {
  assert.equal(count(1112), "1,112");
  assert.equal(count(9860720), "9,860,720");
  assert.equal(count(63), "63");
  assert.equal(bpsLabel(1200), "1,200 bps");
});

test("a gap between two returns is stated in percentage points, not as a percentage", () => {
  assert.equal(points(0.207), "20.70 percentage points");
});
