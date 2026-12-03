/**
 * The "where each rule fired" panel on /policy links one transaction per rule. Each link
 * must be the transaction the chain-verified record holds for that cycle, at that block,
 * with that event; the live gate then re-reads every one from the chain
 * (scripts/verify-receipts.py).
 */
import { strict as assert } from "node:assert";
import { readFileSync } from "node:fs";
import path from "node:path";
import test from "node:test";

const REPO_ROOT = path.resolve(process.cwd(), "..");
const rules = JSON.parse(readFileSync(path.join(process.cwd(), "src", "lib", "rules-fired.json"), "utf8")).rules;
const deployment = JSON.parse(readFileSync(path.join(REPO_ROOT, "deployments", "base-sepolia.json"), "utf8"));
const record = new Map(
  readFileSync(path.join(REPO_ROOT, "agent", "ledger", "chain-events.jsonl"), "utf8")
    .split("\n")
    .filter((line) => line.trim())
    .map((line) => JSON.parse(line))
    .filter((row: any) => typeof row.cycleId === "number")
    .map((row: any) => [row.cycleId, row]),
);
const { EVENT_TOPICS } = (await import("../src/lib/clamps.ts" as string)) as any;

const FIELD: Record<string, Record<string, string>> = {
  reactive: { ProposalClamped: "clamped", ProposalRejected: "rejected", AutonomousExit: "autonomousExit" },
  base: { Rebalanced: "rebalanced" },
};

test("every rule link is the record's own transaction for that cycle, block and event", () => {
  assert.deepEqual(rules.map((rule: any) => rule.flag).sort(), ["ECONOMIC_VETO", "LP_ABOVE_MAX", "STALE", "VOLATILITY_EXIT"]);
  for (const rule of rules) {
    const row: any = record.get(rule.cycleId);
    assert.ok(row, `cycle ${rule.cycleId} is in the chain record`);
    for (const link of rule.links) {
      const event = row[FIELD[link.chain][link.event]];
      assert.ok(event, `cycle ${rule.cycleId} has a ${link.event} in the record`);
      assert.equal(event.txHash, link.txHash);
      assert.equal(event.blockNumber, link.blockNumber);
      const emitter = link.chain === "reactive" ? deployment.reactive.address : deployment.vault;
      assert.equal(link.emitter.toLowerCase(), emitter.toLowerCase());
      if (EVENT_TOPICS[link.event]) assert.equal(link.topic0, EVENT_TOPICS[link.event]);
    }
  }
});

test("each rule's clamp bits or refusal reason are the ones the record names", () => {
  for (const rule of rules) {
    const row: any = record.get(rule.cycleId);
    const names = [
      ...(row.clamped?.clampNames ?? []),
      ...(row.rejected?.reasonNames ?? []),
      ...(row.rebalanced?.clampNames ?? []),
    ];
    assert.ok(names.includes(rule.flag), `cycle ${rule.cycleId} carries ${rule.flag} on chain`);
  }
});
