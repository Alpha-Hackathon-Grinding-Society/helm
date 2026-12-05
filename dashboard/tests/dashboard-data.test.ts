/**
 * Regression tests for the dashboard's data layer.
 *
 * The dashboard had no tests, and it was serving the wrong run: it read a ledger named
 * in the source (`agent/ledger/cycles.jsonl`) instead of the ledger the deployment
 * record names, so the live v2 run showed as an empty cycle log while the v1 file was
 * the only thing it could find. It also mixed units — the ledger records Unix seconds,
 * the page's clock is milliseconds — so every timestamp rendered as a date in 1970 and
 * the freshness check reported an age of 1.8 billion seconds.
 *
 * These tests pin the behaviour that was wrong:
 *
 *   * the ledger comes from the deployment record, and a record without one is an error;
 *   * timestamps and ages are read in seconds;
 *   * a scripted move is identified by its transaction hash, never by time.
 *
 * Run with `npm test` from `dashboard/`.
 */
import { strict as assert } from "node:assert";
import { existsSync, readFileSync } from "node:fs";
import path from "node:path";
import test from "node:test";

const APP_ROOT = process.cwd();
const REPO_ROOT = path.resolve(APP_ROOT, "..");

// Imported dynamically so a missing export fails as an assertion with a readable
// message rather than as a link-time error that takes the whole file down. The
// specifiers are held in variables because Node needs the file extension and the
// project's TypeScript configuration does not allow extensions in import paths.
const deploymentSpec = "../src/lib/deployment.ts";
const formatSpec = "../src/lib/format.ts";
const deploymentModule = await import(deploymentSpec);
const formatModule = await import(formatSpec);

const {
  ledgerPathFor,
  ledgerFreshness,
  evidenceFreshness,
  loadCycles,
  loadChainCycles,
  answeredInRecord,
  scenarioForHash,
  scenarioForChainCycle,
  scenarioLabel,
  loadScenarios,
} = deploymentModule as any;

const { timeLabel } = formatModule as any;

function liveRecord(): any {
  return JSON.parse(
    readFileSync(path.join(REPO_ROOT, "deployments", "base-sepolia.json"), "utf8"),
  );
}

function readJsonl(file: string): any[] {
  return readFileSync(file, "utf8")
    .split("\n")
    .filter((line) => line.trim().length > 0)
    .map((line) => JSON.parse(line));
}

test("the dashboard reads the ledger the deployment record names", () => {
  assert.equal(typeof ledgerPathFor, "function", "ledgerPathFor is missing");

  const record = liveRecord();
  assert.ok(record.ledger, "the deployment record does not name its ledger");

  // With a committed snapshot named, the dashboard reads the snapshot, never the live file.
  const expected = record.ledgerSnapshot ?? record.ledger;
  const resolved = ledgerPathFor(record);
  assert.equal(
    path.basename(resolved),
    path.basename(expected),
    "the loader resolved to a file the deployment record does not name",
  );
  assert.ok(
    existsSync(path.join(REPO_ROOT, expected)),
    `the named ledger ${expected} is not in the repository`,
  );
  assert.ok(
    !resolved.endsWith("agent/ledger/cycles.jsonl"),
    "the loader fell back to a hard-coded filename instead of the named ledger",
  );
});

test("a named ledger snapshot is read instead of the live ledger", () => {
  const resolved = ledgerPathFor({ ledger: "agent/ledger/cycles-v2.jsonl", ledgerSnapshot: "agent/ledger/snapshots/cycles-v2.snapshot.jsonl" });
  assert.ok(!resolved.endsWith("agent/ledger/cycles-v2.jsonl"), "the loader read the live ledger although a snapshot is named");
});

test("a deployment record without a ledger is an error, not a silent default", () => {
  assert.throws(
    () => ledgerPathFor({}),
    /does not name its ledger/,
    "a record with no ledger must not quietly resolve to some other file",
  );
});

test("the ledger's timestamps are Unix seconds and are rendered as dates", () => {
  const record = liveRecord();
  const rows = readJsonl(path.join(REPO_ROOT, record.ledger));
  assert.ok(rows.length > 0, "the live ledger is empty");

  const postedAt = rows[rows.length - 1].posted?.at ?? rows[rows.length - 1].openedAt;
  assert.ok(postedAt > 1_000_000_000, "the ledger timestamp is not Unix seconds");

  const rendered = timeLabel(postedAt);
  assert.match(rendered, /^20\d\d-\d\d-\d\d \d\d:\d\d:\d\dZ$/);
  assert.ok(!rendered.startsWith("1970"), "a Unix-second timestamp rendered as 1970");
});

test("the published cycle list stops at the chain snapshot", async () => {
  const record = liveRecord();
  const chainRows = readJsonl(path.join(REPO_ROOT, "agent", "ledger", "chain-events.jsonl"));
  const covered = new Set(
    chainRows.filter((row: any) => typeof row.cycleId === "number").map((row: any) => row.cycleId),
  );

  const cycles = await loadCycles(record);
  assert.ok(cycles.length > 0, "the published cycle list is empty");

  // The live agent keeps appending after the snapshot is collected. A row newer than the
  // chain record has no chain-verified verdict, so the published page must not count it.
  for (const cycle of cycles) {
    assert.ok(
      covered.has(cycle.cycleId),
      `cycle ${cycle.cycleId} is newer than the chain snapshot but still in the published list`,
    );
  }
});

// Judge-facing regression: the home page printed "73 of 348 opened on chain", dividing
// the committed snapshot's answered count (cycles 1–322) by the live enforcer's cycle id.
test("the answered ratio takes both numbers from the committed chain record", () => {
  assert.equal(typeof answeredInRecord, "function", "answeredInRecord is missing");

  // Five cycles in the record, two answered. The live chain being at cycle 9 must not
  // change either number: the function is not even given it.
  const record = [
    { cycleId: 1, posted: { txHash: "0x1" } },
    { cycleId: 2, posted: null },
    { cycleId: 3, posted: null },
    { cycleId: 4, posted: { txHash: "0x4" } },
    { cycleId: 5 },
  ];
  assert.deepEqual(answeredInRecord(record), { answered: 2, opened: 5, newestCycleId: 5 });
  assert.deepEqual(answeredInRecord([]), { answered: 0, opened: 0, newestCycleId: null });
});

test("the committed record's answered count matches the published cycle list", async () => {
  const chainCycles = await loadChainCycles();
  const cycles = await loadCycles(liveRecord());
  const ratio = answeredInRecord(chainCycles);
  assert.equal(
    ratio.answered,
    cycles.length,
    "the chain record and the published ledger disagree about how many cycles were answered",
  );
  assert.equal(ratio.opened, chainCycles.length);
  assert.ok(ratio.answered <= ratio.opened, "more cycles answered than opened");
  assert.equal(ratio.newestCycleId, chainCycles[chainCycles.length - 1].cycleId);
});

test("the home page's answered stat never divides by the live cycle id", () => {
  const source = readFileSync(path.join(APP_ROOT, "src", "app", "page.tsx"), "utf8");
  const start = source.indexOf('label="Cycles the agent answered"');
  assert.ok(start > 0, "the answered stat is missing from the home page");
  const block = source.slice(start, source.indexOf("/>", start));
  assert.ok(
    !/reactive\.|snapshot\.|vault\.|\.cycleId\b/.test(block),
    "the answered stat reads a live value; both numbers must come from the committed record",
  );
  assert.match(block, /answered\.answered/);
  assert.match(block, /answered\.opened/);
});

test("freshness is measured in seconds, not in milliseconds", () => {
  assert.equal(typeof ledgerFreshness, "function", "ledgerFreshness is missing");

  const nowMs = 1_795_846_434_000; // a fixed "now" in milliseconds
  const oneMinuteAgo = [{ posted: { at: nowMs / 1000 - 60 } }];
  const threeHoursAgo = [{ posted: { at: nowMs / 1000 - 3 * 3600 } }];

  const fresh = ledgerFreshness(oneMinuteAgo, nowMs);
  assert.equal(fresh.stale, false, "a cycle answered a minute ago is not stale");
  assert.ok(
    fresh.ageSec != null && fresh.ageSec >= 55 && fresh.ageSec <= 65,
    `the age is ${fresh.ageSec}s, expected about 60s`,
  );

  const old = ledgerFreshness(threeHoursAgo, nowMs);
  assert.equal(old.stale, true, "a cycle answered three hours ago is stale");
});

test("an empty ledger is stale rather than fresh", () => {
  const result = ledgerFreshness([], 1_795_846_434_000);
  assert.equal(result.stale, true, "no cycles at all must not read as fresh");
});

test("the committed snapshot reports its lag but is not stale for ageing", () => {
  assert.equal(typeof evidenceFreshness, "function", "evidenceFreshness is missing");

  const chainCycles = [
    { cycleId: 4, opened: { openedAt: 1_795_800_000 } },
    { cycleId: 5, opened: { openedAt: 1_795_810_000 } },
  ];
  // Collected ten minutes after the newest cycle opened, read when the chain is at 7.
  const collectedAt = new Date(1_795_810_600 * 1000).toISOString();
  const behind = evidenceFreshness(chainCycles, 7, collectedAt);
  assert.equal(behind.behindCycles, 2, "the record must say how many cycles it is behind");
  assert.equal(behind.stale, false, "a snapshot ageing as the chain advances is not stale");
  assert.equal(behind.completeAtCollection, true);
  assert.equal(behind.newestCycleId, 5);
});

test("a snapshot already behind when collected is stale", () => {
  const chainCycles = [{ cycleId: 5, opened: { openedAt: 1_795_810_000 } }];
  const collectedAt = new Date((1_795_810_000 + 3 * 3600) * 1000).toISOString();
  const stale = evidenceFreshness(chainCycles, 7, collectedAt);
  assert.equal(stale.ageSec, 3 * 3600);
  assert.equal(stale.stale, true, "a collector that stopped short of the head is a defect");
  assert.equal(stale.completeAtCollection, false);
});

test("a scripted move is identified by its transaction hash, not by time", async () => {
  const scenarios = await loadScenarios();
  assert.ok(scenarios.length > 0, "the scenario registry is empty");

  const refused = scenarios.find((s: any) => s.kind === "rejected_proposal");
  assert.ok(refused, "no refused-proposal scenario is registered");
  const refusalTx = refused.lasna?.txHash;
  assert.ok(refusalTx, "the refused scenario has no reaction transaction");

  const byHash = scenarioForHash(refusalTx, scenarios);
  assert.equal(byHash?.id, refused.id, "the refusal was not found by its transaction hash");
  assert.equal(
    scenarioForHash("0x" + "11".repeat(32), scenarios),
    null,
    "an unknown transaction must not be labelled scripted",
  );

  const chainRows = readJsonl(path.join(REPO_ROOT, "agent", "ledger", "chain-events.jsonl"));
  const cycle = chainRows.find((row: any) => row.rejected?.txHash);
  assert.ok(cycle, "the chain record has no refused cycle");
  const labelled = scenarioForChainCycle(cycle, scenarios);
  assert.equal(labelled?.id, refused.id, "the refused cycle was not labelled by hash");
});

test("every scripted scenario has a label a reader can act on", async () => {
  const scenarios = await loadScenarios();
  for (const scenario of scenarios) {
    const label = scenarioLabel(scenario);
    assert.ok(label && label.length > 0, `${scenario.id} has no label`);
    assert.match(label, /scripted/, `${scenario.id} is not labelled as scripted`);
  }
});

test("the backtest page's market move is read from the metrics file", async () => {
  // The page used to state "the price fell 22.41%" in prose. That number survived a
  // re-run of the backtest, so the page and the table above it disagreed. The metrics
  // file now carries the evaluation window and the page reads it; this test pins that.
  const { loadMetrics } = deploymentModule as any;
  const metrics = await loadMetrics();
  assert.ok(metrics, "the dashboard cannot load agent/models/metrics.json");
  const window = metrics.evaluationWindow;
  assert.ok(window, "the metrics file does not carry the evaluation window");
  assert.ok(window.priceStart > 0 && window.priceEnd > 0, "the window prices are missing");
  assert.ok(window.endTs > window.startTs, "the evaluation window has no duration");

  const expected = (window.priceEnd / window.priceStart - 1) * 100;
  assert.ok(
    Math.abs(window.priceChange * 100 - expected) < 1e-6,
    "priceChange is not the ratio of the window's own prices",
  );
});

test("a cycle decided on replayed history is labelled by its own linked transaction", () => {
  const verdict = "0x" + "dd".repeat(32);
  const replay: any = {
    id: "history_replay-1",
    kind: "history_replay",
    bars: 24,
    base: { txHash: "0x" + "cc".repeat(32) },
    reactions: [{ cycleId: 412, txHash: verdict, chain: "lasna" }],
  };
  assert.equal(scenarioForHash(verdict.toUpperCase().replace("0X", "0x"), [replay])?.id, replay.id);
  assert.equal(scenarioLabel(replay), "scripted replay of real history, 24 bars");
  const cycle: any = { cycleId: 412, evaluated: { txHash: verdict } };
  assert.equal(scenarioForChainCycle(cycle, [replay])?.kind, "history_replay");
  const other: any = { cycleId: 413, evaluated: { txHash: "0x" + "ee".repeat(32) } };
  assert.equal(scenarioForChainCycle(other, [replay]), null, "proximity in time is not a link");
});
