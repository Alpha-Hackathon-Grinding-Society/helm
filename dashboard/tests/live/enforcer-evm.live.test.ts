/**
 * Live check (network): the deployed enforcer bytecode, run in-process from Lasna state,
 * reproduces every recorded on-chain verdict.
 *
 * For each evaluated cycle in the chain-verified record it forks Lasna at the block before
 * the verdict, replays the agent's own ProposalPosted log through `react()` as the system
 * contract, and compares the events with what the chain recorded: final share, final
 * range, clamp mask, and whether the contract asked the vault to move (RebalanceRequested)
 * or did not (NoTrade). This is what lets /try say its answers are the contract's.
 *
 *   npm run test:live
 *
 * Not part of `npm test`, which stays offline and deterministic.
 */
import { strict as assert } from "node:assert";
import { readFileSync, writeFileSync } from "node:fs";
import path from "node:path";
import test from "node:test";

const REPO_ROOT = path.resolve(process.cwd(), "..");
const { runEnforcer } = (await import("../../src/lib/enforcer-evm.ts" as string)) as any;
const deployment = JSON.parse(readFileSync(path.join(REPO_ROOT, "deployments", "base-sepolia.json"), "utf8"));
const cycles = readFileSync(path.join(REPO_ROOT, "agent", "ledger", "chain-events.jsonl"), "utf8")
  .split("\n")
  .filter((line) => line.trim())
  .map((line) => JSON.parse(line))
  .filter((row: any) => typeof row.cycleId === "number" && row.evaluated && row.posted)
  .sort((a: any, b: any) => a.cycleId - b.cycleId);

export async function replayRecordedCycle(row: any, limits?: any) {
  return runEnforcer({
    rpc: deployment.reactive.rpc,
    enforcer: deployment.reactive.address,
    vault: deployment.vault,
    originChainId: deployment.chainId,
    block: { number: row.evaluated.blockNumber - 1, timestamp: row.evaluated.evaluatedAt },
    cycleId: row.cycleId,
    openCycle: null,
    proposer: row.posted.proposer,
    limits,
    proposal: {
      lpShareBps: row.posted.lpShareBps,
      rangeWidthBps: row.posted.rangeWidthBps,
      forecastVolBps: row.posted.forecastVolBps,
      forecastYieldBps: row.posted.forecastYieldBps,
      proposedAt: row.posted.proposedAt,
    },
  });
}

test("the deployed bytecode reproduces every recorded verdict", { timeout: 900_000 }, async () => {
  const mismatches: string[] = [];
  const report: any[] = [];
  for (const row of cycles) {
    const answer = await replayRecordedCycle(row);
    const evaluated = answer.events.find((event: any) => event.name === "ProposalEvaluated");
    const moved = answer.events.some((event: any) => event.name === "RebalanceRequested");
    const recordedMoved = Boolean(row.rebalanceRequested);
    report.push({ cycleId: row.cycleId, events: answer.events.map((e: any) => e.name), elapsedMs: answer.elapsedMs, reverted: answer.reverted });
    if (
      !evaluated ||
      evaluated.args.finalLpShareBps !== row.evaluated.finalLpShareBps ||
      evaluated.args.finalRangeWidthBps !== row.evaluated.finalRangeWidthBps ||
      evaluated.args.clampMask !== row.evaluated.clampMask ||
      moved !== recordedMoved
    ) {
      mismatches.push(`${row.cycleId}: ${JSON.stringify(evaluated?.args ?? answer.reverted)} moved=${moved}`);
    }
  }
  if (process.env.HELM_EVM_REPORT) writeFileSync(process.env.HELM_EVM_REPORT, JSON.stringify(report, null, 1));
  assert.ok(cycles.length >= 60, `expected the full record, got ${cycles.length}`);
  assert.deepEqual(mismatches, []);
});
