import { NextResponse } from "next/server";
import {
  loadChainCycles,
  loadCycles,
  loadDeployment,
  loadMetrics,
  loadScenarios,
  ledgerFreshness,
  evidenceFreshness,
  loadChainSnapshotMeta,
} from "@/lib/deployment";
import { readChainStateWithTimeout } from "@/lib/chain";
import { publishedLedger } from "@/lib/ledger-snapshot";
import { buildIntegrationLegs, buildSubscriptions } from "@/lib/integration";

export const dynamic = "force-dynamic";
export const revalidate = 0;

/**
 * Helm's proof bundle.
 *
 * One JSON document with the deployment record, the live chain state, every cycle in the
 * agent's ledger with its transaction hashes, the same cycles read back off both chains,
 * and the backtest summary. A judge can curl this and then check every hash against the
 * block explorer without trusting the dashboard's rendering of them.
 */
export async function GET() {
  const deployment = await loadDeployment();
  const [cycles, chainCycles, metrics, scenarios, snapshot, snapshotMeta] = await Promise.all([
    loadCycles(deployment),
    loadChainCycles(),
    loadMetrics(),
    loadScenarios(),
    readChainStateWithTimeout(deployment),
    loadChainSnapshotMeta(),
  ]);

  const freshness = ledgerFreshness(cycles, snapshot.fetchedAt);
  const evidence = evidenceFreshness(
    chainCycles,
    snapshot.reactive?.cycleId ?? null,
    snapshotMeta?.generatedAt ?? null,
  );

  const strategies = metrics
    ? Object.fromEntries(
        Object.entries(metrics.strategies).map(([name, result]) => [
          name,
          {
            totalReturn: result.total_return,
            annualisedReturn: result.annualised_return,
            annualisedVol: result.annualised_vol,
            sharpe: result.sharpe,
            maxDrawdown: result.max_drawdown,
            trades: result.trades,
            averageAllocation: result.average_allocation,
            rebalanceCost: result.rebalance_cost,
            feesEarned: result.fees_earned,
          },
        ]),
      )
    : null;

  const clamped = cycles.filter((cycle) => {
    const evaluated = cycle.chain.evaluated;
    return (
      evaluated &&
      (evaluated.modelLpShareBps !== evaluated.finalLpShareBps ||
        evaluated.modelRangeWidthBps !== evaluated.finalRangeWidthBps)
    );
  });

  // The integration question a judge actually asks is "does the reactive contract do real
  // work, or is it bolted on?". The answer is a join: one cycleId, an origin request, an
  // agent proposal, the contract's evaluation, and the callback that moved the money. The
  // join itself is a tested pure function (`src/lib/integration.ts`); here it is read off
  // the committed chain record. `scripts/verify-deployment.sh` re-reads one decisive
  // receipt per full cycle — the event that closed it — from the chain.
  const fullCycles = chainCycles.filter((cycle) => cycle.fullCycle);
  const legs = buildIntegrationLegs(chainCycles, deployment.agent).map((leg) =>
    leg.callback ? { ...leg, callback: { ...leg.callback, to: deployment.vault } } : leg,
  );
  const incompleteCycleIds = legs.filter((leg) => !leg.complete).map((leg) => leg.cycleId);

  return NextResponse.json(
    {
      generatedAt: new Date().toISOString(),
      project: "Helm",
      tagline: "The model proposes. The contract decides.",
      integration: {
        joinKey: "cycleId",
        reactive: {
          network: deployment.reactive.network,
          chainId: deployment.reactive.chainId,
          contract: deployment.reactive.address,
          explorer: deployment.reactive.explorer,
          systemContract: deployment.reactive.systemContract,
          callbackProxy: deployment.callbackProxy,
          cronTopic: deployment.reactive.cronTopic,
          callbackGasLimit: 2_000_000,
        },
        destination: {
          chainId: deployment.chainId,
          network: deployment.chain,
          vault: deployment.vault,
          explorer: deployment.explorer,
        },
        subscriptions: buildSubscriptions(deployment),
        authorization: [
          "only the Reactive system contract can call react()",
          "a callback reaches the vault only through the pinned proxy, which injects the enforcer's address",
          "the vault accepts a proposal only from the registered agent",
          "the vault accepts a decision only for a cycle newer than the last it requested",
          "the enforcer judges a proposal only while that cycle is the pending one",
        ],
        legs,
        verified: {
          fullCycles: fullCycles.length,
          joinsComplete: legs.length - incompleteCycleIds.length,
          allJoinsComplete: incompleteCycleIds.length === 0,
          incompleteCycleIds,
          scope: "structural join over the committed chain record; one decisive receipt per full cycle is re-read from the chain by scripts/verify-deployment.sh",
        },
      },
      deployment,
      live: snapshot,
      cycles: {
        // The agent's own view: what it answered, and what it saw when it answered. The
        // chain's view is in `onChain`. Each block says which record it is read from, and
        // the published build is filtered to the committed chain snapshot's window so the
        // answered count cannot describe a later moment than the evidence beside it.
        scope: `agent ledger: ${publishedLedger(deployment)}, filtered to the cycles in the committed chain snapshot. Newer answers appear at the next collection; the chain-scoped counts are in onChain.`,
        count: cycles.length,
        clampedCount: clamped.length,
        executedCount: cycles.filter((cycle) => cycle.chain.rebalance).length,
        ledger: publishedLedger(deployment),
        freshness: {
          lastAnswerAgeSec: freshness.ageSec,
          stale: freshness.stale,
          basis: "age of the newest answer in the committed record above, not of the live agent; the agent's live status is live.agent",
        },
        log: cycles,
      },
      onChain: {
        cycles: chainCycles.length,
        fullCycles: chainCycles.filter((cycle) => cycle.fullCycle).length,
        clampedCount: chainCycles.filter((cycle) => cycle.evaluated && cycle.evaluated.clampMask !== 0).length,
        economicVetoCount: chainCycles.filter(
          (cycle) => cycle.evaluated && (cycle.evaluated.clampMask & (1 << 5)) !== 0,
        ).length,
        rejectedCount: chainCycles.filter((cycle) => cycle.rejected).length,
        autonomousExitCount: chainCycles.filter((cycle) => cycle.autonomousExit).length,
        rebalanceCount: chainCycles.filter((cycle) => cycle.rebalanced).length,
        // The committed record is a snapshot, so it ages as the chain advances. The lag
        // is published as information; `stale` is reserved for a snapshot that was
        // already behind when the collector wrote it.
        evidenceAgeSec: evidence.ageSec,
        cyclesBehindChain: evidence.behindCycles,
        stale: evidence.stale,
        snapshot: {
          collectedAt: evidence.collectedAt,
          newestCycleId: evidence.newestCycleId,
          ageAtCollectionSec: evidence.ageSec,
          behindLiveChain: evidence.behindCycles,
          completeAtCollection: evidence.completeAtCollection,
          scope:
            "committed evidence snapshot: it ages as the chain advances, which is not a liveness signal. `stale` is true only when the snapshot was already behind when it was collected.",
        },
        log: chainCycles,
      },
      // Every operator-made move, so a reader of the JSON can tell a scripted move from
      // an organic one without having to find the registry by hand.
      scriptedScenarios: scenarios,
      backtest: metrics
        ? {
            trainedAt: metrics.trainedAt,
            pool: metrics.pool ?? null,
            poolFeeBps: metrics.poolFeeBps ?? null,
            historyBars: metrics.historyBars,
            barSeconds: metrics.barSeconds ?? null,
            windowStart: metrics.windowStart ?? null,
            windowEnd: metrics.windowEnd ?? null,
            datasetRows: metrics.datasetRows,
            trainRows: metrics.trainRows,
            evaluationRows: metrics.evaluationRows,
            horizonHours: metrics.horizonHours,
            lendingAprBps: metrics.lendingAprBps,
            capitalUsd: metrics.capitalUsd,
            report: metrics.report,
            strategies,
          }
        : null,
    },
    { headers: { "cache-control": "no-store" } },
  );
}
