/**
 * /try validates input on HelmVault.setLimits' own revert conditions and refuses unknown or
 * repeated parameters, so a typo cannot silently fall back to a default.
 */
import { strict as assert } from "node:assert";
import test from "node:test";

const { parseTryInput, tryQuery } = (await import("../src/lib/try-input.ts" as string)) as any;
const deployed = { lpShareMinBps: 0, lpShareMaxBps: 4000, rangeWidthMinBps: 500, rangeWidthMaxBps: 4000, volExitLevelBps: 1200, minTradeBps: 1000 };

test("defaults are the deployed limits and a sample 90% ask", () => {
  const parsed = parseTryInput({}, deployed);
  assert.equal(parsed.ok, true);
  assert.deepEqual(parsed.input.limits, deployed);
  assert.deepEqual(parsed.input.proposal, { lpShareBps: 9000, rangeWidthBps: 1000 });
  assert.equal(parsed.input.late, false);
});

test("the vault's setLimits refusals are refused here too", () => {
  for (const params of [{ lpMin: "5000", lpMax: "4000" }, { lpMax: "0" }, { rangeMin: "0" }, { rangeMin: "5000", rangeMax: "4000" }]) {
    assert.equal(parseTryInput(params, deployed).ok, false, JSON.stringify(params));
  }
});

test("malformed, oversized, repeated and unknown parameters are refused", () => {
  for (const params of [{ lpMax: "4e3" }, { lpMax: "-1" }, { lpMax: "10001" }, { ask: "10001" }, { lpMax: ["1", "2"] }, { lpmax: "9000" }, { late: "yes" }]) {
    const parsed = parseTryInput(params, deployed);
    assert.equal(parsed.ok, false, JSON.stringify(params));
  }
});

test("the query round-trips", () => {
  const parsed = parseTryInput({ lpMax: "6000", ask: "7500", late: "1" }, deployed);
  const again = parseTryInput(Object.fromEntries(new URLSearchParams(tryQuery(parsed.input))), deployed);
  assert.deepEqual(again.input, parsed.input);
});
