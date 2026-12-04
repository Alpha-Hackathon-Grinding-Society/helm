import { test } from "node:test";
import assert from "node:assert/strict";
import { ledgerSnapshotLabel } from "../src/lib/ledger-snapshot.ts";

test("the snapshot label names its cycle range and its UTC time", () => {
  assert.equal(
    ledgerSnapshotLabel({ takenAt: "2026-12-04T21:27:40Z", cycles: { from: 1, to: 539 } }),
    "cycles 1–539, taken 21:27 UTC on 4 December 2026",
  );
});
