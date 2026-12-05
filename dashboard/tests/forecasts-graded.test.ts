import { test } from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { gradedInRecord } from "../src/lib/forecasts-graded.ts";

test("graded forecasts are counted from the record, up to the snapshot's last cycle", () => {
  const cycles = [
    { cycleId: 1, forecastGraded: { volErrBps: 1 } },
    { cycleId: 2 },
    { cycleId: 3, forecastGraded: { volErrBps: 2 } },
    { cycleId: 4, forecastGraded: { volErrBps: 3 } },
  ];
  assert.equal(gradedInRecord(cycles), 3);
  assert.equal(gradedInRecord(cycles, 3), 2);
  assert.equal(gradedInRecord(cycles, null), 3);
});

test("the committed record's graded count is the registry's, the number the README quotes", () => {
  // On 5 December the README said 141 while the record held 185 and the dashboard showed the
  // live count; the page now leads with this number, so it must be the registry's.
  const root = new URL("../../", import.meta.url);
  const lines = readFileSync(new URL("agent/ledger/chain-events.jsonl", root), "utf8").split("\n").filter(Boolean);
  const records = lines.slice(1).map((line) => JSON.parse(line));
  const snapshot = JSON.parse(readFileSync(new URL("agent/ledger/snapshots/snapshot.json", root), "utf8"));
  const registry = readFileSync(new URL("docs/CLAIMS.md", root), "utf8");
  const row = registry.match(/^\| Forecasts graded on chain \| \*\*(\d+)\*\* \|/m);
  assert.ok(row, "the registry has a 'Forecasts graded on chain' row");
  assert.equal(gradedInRecord(records, snapshot.cycles.to), Number(row[1]));
});
