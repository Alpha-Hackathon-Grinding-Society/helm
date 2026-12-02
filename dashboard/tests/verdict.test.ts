/**
 * Regression tests for the verdict rule.
 *
 * A judge watched the demo and saw cycle 19 rendered as "clamped, enforced 0.00%", with a
 * clamp mask the chain never emitted. Cycle 19 was refused as `STALE`: the contract never
 * judged the number. The page had fallen back to the agent's *expected* values, which are
 * the model's guess at the verdict, not a result. The safety story is the product, so a
 * refused proposal has to look refused.
 *
 * The rule is now one function: only a number the chain emitted can be called "enforced".
 * These tests pin the four cases that used to be conflated — refused, judged-with-clamp,
 * judged-without-clamp, and no verdict at all — plus the duplicate refusal for cycle 5,
 * which is an extra refusal and not that cycle's outcome.
 *
 * Run with `npm test` from `dashboard/`.
 */
import { strict as assert } from "node:assert";
import { readFileSync } from "node:fs";
import path from "node:path";
import test from "node:test";

const APP_ROOT = process.cwd();
const REPO_ROOT = path.resolve(APP_ROOT, "..");

const verdictSpec = "../src/lib/verdict.ts";
const verdictModule = await import(verdictSpec);
const { resolveVerdict, verdictOutcome } = verdictModule as any;

function chainRecord(cycleId: number): any {
  const file = path.join(REPO_ROOT, "agent", "ledger", "chain-events.jsonl");
  const records = readFileSync(file, "utf8")
    .split("\n")
    .filter((line) => line.trim())
    .map((line) => JSON.parse(line))
    .filter((record: any) => typeof record.cycleId === "number");
  const record = records.find((row: any) => row.cycleId === cycleId);
  assert.ok(record, `cycle ${cycleId} is in the committed chain record`);
  return record;
}

test("a refused proposal has no enforced number", () => {
  // Cycle 19 is real: the contract refused the proposal as STALE before judging it.
  const record = chainRecord(19);
  assert.equal(record.rejected.reasonNames.join(","), "STALE");

  const verdict = resolveVerdict(record, {
    // The agent's ledger copy has no evaluation either. The old page reached past this
    // and printed the proposal's expected values; the resolver has no such input.
    evaluated: null,
    rejected: null,
  });

  assert.equal(verdict.refused, true);
  assert.equal(verdict.judged, false);
  assert.equal(verdict.enforcedLpShareBps, null);
  assert.equal(verdict.enforcedRangeWidthBps, null);
  assert.equal(verdict.clampMask, null);
  assert.deepEqual(verdict.refusedNames, ["STALE"]);
  assert.deepEqual(verdict.clampNames, []);
  // The refusal link is the transaction the contract emitted, not an absent evaluation.
  assert.equal(verdict.verdictTxHash, record.rejected.txHash);
  assert.deepEqual(verdictOutcome(verdict, false), { label: "rejected", kind: "veto" });
});

test("a judged proposal reports the chain's number, not the model's", () => {
  // Cycle 207: the model proposed 82.67% LP, the contract clamped to 0 and exited on
  // volatility. The enforced figure comes from the evaluation event.
  const record = chainRecord(207);
  const verdict = resolveVerdict(record, { evaluated: null });

  assert.equal(verdict.refused, false);
  assert.equal(verdict.judged, true);
  assert.equal(verdict.enforcedLpShareBps, 0);
  assert.equal(verdict.enforcedRangeWidthBps, 4000);
  assert.equal(verdict.clampMask, 17);
  assert.deepEqual(verdict.clampNames, ["LP_ABOVE_MAX", "VOLATILITY_EXIT"]);
  // Regression: the agent ledger has no evaluation for cycle 207, but the chain record
  // does. The card must link this transaction instead of rendering `verdict —` beside
  // ProposalClamped.
  assert.ok(record.evaluated.txHash);
  assert.equal(verdict.verdictTxHash, record.evaluated.txHash);
  assert.deepEqual(verdictOutcome(verdict, true), { label: "no trade", kind: "plain" });
});

test("a judged proposal with no clamp is executed, not clamped", () => {
  const verdict = resolveVerdict(
    {
      evaluated: {
        modelLpShareBps: 5000,
        finalLpShareBps: 5000,
        modelRangeWidthBps: 4000,
        finalRangeWidthBps: 4000,
        clampMask: 0,
      },
    },
    undefined,
  );

  assert.equal(verdict.judged, true);
  assert.equal(verdict.clampMask, 0);
  assert.equal(verdict.enforcedLpShareBps, 5000);
  assert.deepEqual(verdictOutcome(verdict, false), { label: "executed", kind: "ok" });
});

test("a proposal with no verdict shows nothing enforced", () => {
  const verdict = resolveVerdict({ evaluated: null, rejected: null }, undefined);

  assert.equal(verdict.refused, false);
  assert.equal(verdict.judged, false);
  assert.equal(verdict.enforcedLpShareBps, null);
  assert.equal(verdict.clampMask, null);
  assert.equal(verdict.verdictTxHash, null);
  assert.deepEqual(verdictOutcome(verdict, false), { label: "posted", kind: "plain" });
});

test("a duplicate refusal is not the judged cycle's outcome", () => {
  // Cycle 5 was clamped (mask 33) and became a no-trade; a later proposal for the same
  // spent cycle was then refused as CYCLE_MISMATCH. The cycle's outcome is the
  // evaluation. The refusal is shown as an extra, not as the verdict.
  const record = chainRecord(5);
  assert.equal(record.evaluated.clampMask, 33);
  assert.equal(record.rejected.reasonNames.join(","), "CYCLE_MISMATCH");

  const verdict = resolveVerdict(record, undefined);

  assert.equal(verdict.refused, false);
  assert.equal(verdict.judged, true);
  assert.equal(verdict.clampMask, 33);
  assert.deepEqual(verdict.refusedNames, []);
  assert.deepEqual(verdict.extraRefusalNames, ["CYCLE_MISMATCH"]);
  assert.equal(verdict.verdictTxHash, record.evaluated.txHash);
  assert.notEqual(verdict.verdictTxHash, record.rejected.txHash);
  assert.deepEqual(verdictOutcome(verdict, true), { label: "no trade", kind: "plain" });
});

test("the chain record wins over the agent's ledger for the same cycle", () => {
  // The agent logs what it believed when it answered; the collector logs what the chain
  // emitted. The chain is the authority, so its evaluation is the one rendered.
  const verdict = resolveVerdict(
    {
      evaluated: {
        modelLpShareBps: 9000,
        finalLpShareBps: 6000,
        modelRangeWidthBps: 4000,
        finalRangeWidthBps: 4000,
        clampMask: 1,
        txHash: "0xchain",
      },
    },
    {
      evaluated: {
        modelLpShareBps: 9000,
        finalLpShareBps: 9000,
        modelRangeWidthBps: 4000,
        finalRangeWidthBps: 4000,
        clampMask: 0,
        txHash: "0xledger",
      },
    },
  );

  assert.equal(verdict.enforcedLpShareBps, 6000);
  assert.equal(verdict.clampMask, 1);
  assert.equal(verdict.verdictTxHash, "0xchain");
  assert.deepEqual(verdict.clampNames, ["LP_ABOVE_MAX"]);
});

test("the ledger is the fallback when the collector has not written the cycle yet", () => {
  const verdict = resolveVerdict(undefined, {
    evaluated: {
      modelLpShareBps: 3000,
      finalLpShareBps: 3000,
      modelRangeWidthBps: 5000,
      finalRangeWidthBps: 5000,
      clampMask: 0,
      txHash: "0xledger",
    },
  });

  assert.equal(verdict.judged, true);
  assert.equal(verdict.enforcedLpShareBps, 3000);
  assert.equal(verdict.verdictTxHash, "0xledger");
  assert.deepEqual(verdictOutcome(verdict, false), { label: "executed", kind: "ok" });
});
