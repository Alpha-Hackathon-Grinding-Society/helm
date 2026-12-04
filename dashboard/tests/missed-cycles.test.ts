import { test } from "node:test";
import assert from "node:assert/strict";
import { missedBreakdown, missedReason, type OutageWindow } from "../src/lib/missed-cycles.ts";

const windows: OutageWindow[] = [
  { from: 506, to: 516, cause: "the laptop slept: its lid was closed", kind: "host" },
  { from: 503, to: 503, cause: "the RPC dropped the connection", kind: "error" },
  { from: 329, to: 329, cause: "the agent refused to answer on stale market history", kind: "declined" },
];

test("a sleeping laptop is a host gap, never the agent's choice", () => {
  assert.deepEqual(missedReason(510, windows), {
    kind: "host",
    label: "host gap (agent suspended)",
    cause: "the laptop slept: its lid was closed",
  });
  assert.equal(missedReason(329, windows).label, "agent chose not to act");
  assert.equal(missedReason(503, windows).label, "agent error");
});

test("a miss outside every recorded window is undiagnosed, not guessed", () => {
  assert.deepEqual(missedReason(200, windows), { kind: "undiagnosed", label: "undiagnosed", cause: null });
  assert.deepEqual(missedBreakdown([506, 516, 503, 329, 200], windows), { host: 2, error: 1, declined: 1, undiagnosed: 1 });
});
