/**
 * The redesign's accessibility rules, pinned to the stylesheet so a later colour or size
 * change cannot quietly break them.
 *
 * 1. Every text colour reads at 4.5:1 or better on every surface it sits on (WCAG AA).
 * 2. Buttons are at least 44 px tall (touch target).
 * 3. Under prefers-reduced-motion the verdict animation does not play or wait.
 */
import { strict as assert } from "node:assert";
import { readFileSync } from "node:fs";
import test from "node:test";

const css = readFileSync(new URL("../src/app/globals.css", import.meta.url), "utf8");
const root = css.match(/:root\s*\{([\s\S]*?)\n\}/)?.[1] ?? "";
const token = (name: string): string => {
  const value = root.match(new RegExp(`--${name}:\\s*(#[0-9a-fA-F]{6})`))?.[1];
  assert.ok(value, `--${name} is not a hex colour in :root`);
  return value!;
};

function luminance(hex: string): number {
  const channels = [1, 3, 5].map((i) => parseInt(hex.slice(i, i + 2), 16) / 255);
  const [r, g, b] = channels.map((c) => (c <= 0.03928 ? c / 12.92 : ((c + 0.055) / 1.055) ** 2.4));
  return 0.2126 * r + 0.7152 * g + 0.0722 * b;
}

function contrast(a: string, b: string): number {
  const [hi, lo] = [luminance(a), luminance(b)].sort((x, y) => y - x);
  return (hi + 0.05) / (lo + 0.05);
}

test("text on the ink surfaces reads at 4.5:1 or better", () => {
  for (const text of ["ink", "ink-dim", "ink-faint", "clamp", "lp", "lending", "veto"]) {
    for (const surface of ["bg-deep", "bg", "bg-raised", "bg-active"]) {
      const ratio = contrast(token(text), token(surface));
      assert.ok(ratio >= 4.5, `--${text} on --${surface} is ${ratio.toFixed(2)}:1`);
    }
  }
});

test("text on the paper bands reads at 4.5:1 or better", () => {
  for (const text of ["paper-ink", "paper-dim", "paper-accent"]) {
    for (const surface of ["paper", "paper-band", "paper-card"]) {
      const ratio = contrast(token(text), token(surface));
      assert.ok(ratio >= 4.5, `--${text} on --${surface} is ${ratio.toFixed(2)}:1`);
    }
  }
});

test("buttons are touch targets of at least 44 px", () => {
  const rule = css.match(/\n\.button\s*\{[^}]*\}/)?.[0] ?? "";
  const height = Number(rule.match(/min-height:\s*(\d+)px/)?.[1]);
  assert.ok(height >= 44, `.button min-height is ${height}px`);
});

test("reduced motion removes the verdict's delay as well as its duration", () => {
  const block = css.match(/@media \(prefers-reduced-motion: reduce\)\s*\{[\s\S]*?\n\}/)?.[0] ?? "";
  assert.match(block, /animation-duration:\s*0\.01ms\s*!important/);
  assert.match(block, /animation-delay:\s*0ms\s*!important/);
  assert.match(css, /\.gauge\.animate \.split-lp[^{]*\{[^}]*animation:/, "the verdict animation exists");
});

const cyclesPage = readFileSync(new URL("../src/app/cycles/page.tsx", import.meta.url), "utf8");
const deepLinkCss = readFileSync(new URL("../src/app/globals.css", import.meta.url), "utf8");

test("every cycle card has an id a link can target", () => {
  assert.ok(cyclesPage.includes("id={`cycle-${cycle.cycleId}`}"));
});

test("a linked cycle card replays its recorded cut after paint, clear of the sticky bar", () => {
  const replay = readFileSync(new URL("../src/components/replay-target.tsx", import.meta.url), "utf8");
  assert.ok(cyclesPage.includes("<ReplayTarget />"), "the cycles page mounts the replay");
  assert.match(replay, /classList\.add\("animate"\)/);
  assert.match(replay, /hashchange/);
  assert.match(deepLinkCss, /\.panel\[id\^="cycle-"\] \{\s*scroll-margin-top: 88px/);
});
