import { test } from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { ledgerSnapshotLabel, publishedLedger } from "../src/lib/ledger-snapshot.ts";

test("the snapshot label names its cycle range and its UTC time", () => {
  assert.equal(
    ledgerSnapshotLabel({ takenAt: "2026-12-04T21:27:40Z", cycles: { from: 1, to: 539 } }),
    "cycles 1–539, taken 21:27 UTC on 4 December 2026",
  );
});

test("the committed-record note is informational: the record's last cycle, its time, the chain's cycle", async () => {
  const { committedRecordNote } = await import("../src/lib/ledger-snapshot.ts");
  const meta = { takenAt: "2026-12-05T06:00:50Z", cycles: { from: 1, to: 567 } };
  assert.equal(
    committedRecordNote(meta, 571),
    "Showing the committed record to cycle 567, taken at 06:00 UTC on 5 December 2026. The chain is at cycle 571.",
  );
  assert.equal(committedRecordNote(meta, null), "Showing the committed record to cycle 567, taken at 06:00 UTC on 5 December 2026.");
  assert.doesNotMatch(committedRecordNote(meta, 571), /stale|warning|error/i);
});

test("pages name the committed snapshot as the file they read, not the growing live ledger", () => {
  const deployment = JSON.parse(
    readFileSync(new URL("../../deployments/base-sepolia.json", import.meta.url), "utf8"),
  ) as { ledger: string; ledgerSnapshot?: string };
  assert.equal(publishedLedger(deployment), "agent/ledger/snapshots/cycles-v2.snapshot.jsonl");
  assert.equal(publishedLedger({ ledger: "agent/ledger/cycles-v2.jsonl" }), "agent/ledger/cycles-v2.jsonl");
});
