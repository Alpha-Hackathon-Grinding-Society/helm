import Link from "next/link";
import {
  loadChainCycles,
  loadCycles,
  loadDeployment,
  loadLedgerSnapshotMeta,
  loadScenarios,
  scenarioForChainCycle,
  scenarioLabel,
} from "@/lib/deployment";
import { verdictEventName, verdictTopic } from "@/lib/clamps";
import { resolveVerdict, verdictOutcome } from "@/lib/verdict";
import { SplitBar } from "@/components/split-bar";
import { ReplayTarget } from "@/components/replay-target";
import { Badge, EmptyState, Panel, TxLink, bpsLabel, bpsPct, timeLabel } from "@/components/bits";
import { missedReason, type OutageWindow } from "@/lib/missed-cycles";
import { readOutageWindows } from "@/lib/missed-cycles-file";
import { committedRecordNote, ledgerSnapshotLabel, publishedLedger } from "@/lib/ledger-snapshot";
import { readChainStateWithTimeout } from "@/lib/chain";

/** An unanswered cycle says which kind of miss it was: host gap, the agent's choice, or its error. */
function missedText(cycleId: number, waitedSec: number, windows: OutageWindow[]): string {
  const why = missedReason(cycleId, windows);
  return `expired after ${waitedSec}s: ${why.label}${why.cause ? ` (${why.cause})` : ""}`;
}

export const dynamic = "force-dynamic";
export const revalidate = 0;

export default async function CyclesPage() {
  const deployment = await loadDeployment();
  const outages = readOutageWindows();
  const ledgerSnapshot = await loadLedgerSnapshotMeta();
  const [cycles, chainCycles, scenarios, live] = await Promise.all([
    loadCycles(deployment),
    loadChainCycles(),
    loadScenarios(),
    // Only the enforcer's current cycle id is used here, for the committed-record note.
    readChainStateWithTimeout(deployment, 8_000).catch(() => null),
  ]);
  // The chain record is the authority on proposals clamped: it contains every proposal
  // the contract judged, not only the ones the agent logged. The agent-ledger copy is
  // shown per cycle below, where it belongs.

  // The chain record and the agent's ledger are two views of the same cycles. The agent
  // writes what it believed when it answered; the collector writes what the chains
  // emitted afterwards. The event's topic0 lives only in the chain record, because only
  // the collector matched the log by topic in the first place — so the verdict is read
  // from there, and the agent's copy is the fallback.
  const chainByCycle = new Map(chainCycles.map((record) => [record.cycleId, record]));

  const chainSummary = {
    cycles: chainCycles.length,
    full: chainCycles.filter((c) => c.fullCycle).length,
    clamped: chainCycles.filter((c) => c.evaluated && c.evaluated.clampMask !== 0).length,
    vetoed: chainCycles.filter(
      (c) => c.evaluated && (c.evaluated.clampMask & (1 << 5)) !== 0,
    ).length,
    rejected: chainCycles.filter((c) => c.rejected).length,
    exits: chainCycles.filter((c) => c.autonomousExit).length,
    moved: chainCycles.filter((c) => c.rebalanced).length,
  };

  return (
    <>
      <ReplayTarget />
      <div className="section-head">
        <div>
          <div className="eyebrow">
            agent ledger ·{" "}
            {ledgerSnapshot
              ? `committed snapshot ${deployment.ledgerSnapshot}: ${ledgerSnapshotLabel(ledgerSnapshot)}`
              : deployment.ledger}
          </div>
          <h1 style={{ marginTop: 4 }}>Cycle log</h1>
          {ledgerSnapshot ? (
            <p className="tiny dim" style={{ marginTop: "var(--space-2)" }}>
              {committedRecordNote(ledgerSnapshot, live?.reactive?.cycleId ?? null)}
            </p>
          ) : null}
        </div>
        <div className="row">
          <Badge kind="plain">{cycles.length} answered by the agent</Badge>
          <Badge kind="clamp">{chainSummary.clamped} proposals clamped on chain</Badge>
          <a className="button" href="/proof.json">
            Machine-readable
          </a>
        </div>
      </div>

      {cycles.length === 0 ? (
        <Panel title="Nothing logged yet">
          <EmptyState title="The ledger is empty">
            The agent writes one JSON object per cycle to{" "}
            <code>{deployment.ledger}</code>. Each entry carries the cycle id, the
            decision-request transaction, the raw model number, the contract&apos;s
            verdict and the transaction hash of the rebalance.
          </EmptyState>
        </Panel>
      ) : (
        <div className="stack">
          {cycles
            .slice()
            .reverse()
            .map((cycle) => {
              const chainRecord = chainByCycle.get(cycle.cycleId);
              // The chain record is the authority on what the contract did; the agent's
              // ledger is the fallback. `resolveVerdict` is the only place that decides
              // what may be called "enforced", so a refused proposal cannot be rendered
              // with the model's expected numbers standing in for a verdict.
              const verdict = resolveVerdict(chainRecord, cycle.chain);
              const outcome = verdictOutcome(verdict, Boolean(cycle.chain.noTrade));
              const refused = verdict.refused;
              const final = verdict.enforcedLpShareBps;
              const model = cycle.proposal.modelAllocationBps;
              const eventName =
                verdictEventName(chainRecord ?? {}) ?? verdictEventName(cycle.chain);
              const topic = verdictTopic(chainRecord ?? {}) ?? verdictTopic(cycle.chain);
              return (
                <Panel
                  key={cycle.cycleId}
                  id={`cycle-${cycle.cycleId}`}
                  title={`Cycle ${cycle.cycleId}`}
                  eyebrow={`opened ${timeLabel(cycle.openedAt)}`}
                  actions={
                    <>
                      <Badge kind={outcome.kind}>{outcome.label}</Badge>
                      <TxLink
                        href=""
                        hash={cycle.posted.txHash}
                        explorer={deployment.explorer}
                      />
                    </>
                  }
                >
                  {refused ? (
                    <div className="note" style={{ marginTop: "var(--space-3)" }}>
                      <strong>Refused before evaluation.</strong> The contract read the
                      proposal and sent it back as{" "}
                      <code>{verdict.refusedNames.join(", ") || "a refusal"}</code>. It
                      never judged the number, so there is no enforced figure, no clamp mask
                      and no funds moved.
                    </div>
                  ) : final == null ? (
                    <div className="note" style={{ marginTop: "var(--space-3)" }}>
                      <strong>No verdict in the record.</strong> The proposal was posted,
                      but the committed chain record holds no evaluation event for it, so
                      there is no enforced figure to show.
                    </div>
                  ) : (
                    <SplitBar
                      modelLpShareBps={model}
                      finalLpShareBps={final}
                      label={`Cycle ${cycle.cycleId}`}
                    />
                  )}

                  <div className="table-wrap" style={{ marginTop: "var(--space-4)" }}>
                    <table>
                      <tbody>
                        <tr>
                          <td className="eyebrow">model number</td>
                          <td className="num">{bpsPct(model)}</td>
                          <td className="eyebrow">enforced</td>
                          <td className="num">{final == null ? "—" : bpsPct(final)}</td>
                          <td className="eyebrow">range</td>
                          <td className="num">
                            {verdict.enforcedRangeWidthBps == null
                              ? "—"
                              : bpsPct(verdict.enforcedRangeWidthBps)}
                          </td>
                        </tr>
                        <tr>
                          <td className="eyebrow">clamp mask</td>
                          <td className="num">
                            {verdict.clampMask == null ? "—" : verdict.clampMask}
                          </td>
                          <td className="eyebrow">reasons</td>
                          <td colSpan={3} className="small dim">
                            {refused
                              ? `refused: ${verdict.refusedNames.join(", ")}`
                              : verdict.judged
                                ? verdict.clampNames.join(", ") ||
                                  "none — the model was inside the envelope"
                                : cycle.proposal.expectedClampMaskName.length > 0
                                  ? `expected: ${cycle.proposal.expectedClampMaskName.join(", ")}`
                                  : "none — the model was inside the envelope"}
                            {verdict.extraRefusalNames.length > 0 ? (
                              <>
                                {" · a later proposal for this cycle was refused: "}
                                {verdict.extraRefusalNames.join(", ")}
                              </>
                            ) : null}
                          </td>
                        </tr>
                        <tr>
                          <td className="eyebrow">decision request</td>
                          <td className="num">
                            <TxLink
                              href=""
                              hash={cycle.decisionRequestTx}
                              explorer={deployment.explorer}
                            />
                          </td>
                          <td className="eyebrow">verdict</td>
                          <td className="num">
                            {verdict.verdictTxHash ? (
                              <TxLink
                                href=""
                                hash={verdict.verdictTxHash}
                                explorer={deployment.reactive.explorer}
                              />
                            ) : (
                              "—"
                            )}
                            {eventName ? (
                              <div className="small faint">
                                {eventName}
                                {topic ? (
                                  <>
                                    <br />
                                    topic0 {topic.slice(0, 10)}…
                                  </>
                                ) : null}
                              </div>
                            ) : null}
                          </td>
                          <td className="eyebrow">rebalance</td>
                          <td className="num">
                            {cycle.chain.rebalance?.transactionHash ? (
                              <TxLink
                                href=""
                                hash={cycle.chain.rebalance.transactionHash}
                                explorer={deployment.explorer}
                              />
                            ) : (
                              "—"
                            )}
                          </td>
                        </tr>
                        <tr>
                          <td className="eyebrow">latency open→post</td>
                          <td className="num">
                            {cycle.latency?.openToPostMs != null
                              ? `${cycle.latency.openToPostMs}ms`
                              : "—"}
                          </td>
                          <td className="eyebrow">open→verdict</td>
                          <td className="num">
                            {cycle.latency?.openToEvaluatedMs != null
                              ? `${cycle.latency.openToEvaluatedMs}ms`
                              : "—"}
                          </td>
                          <td className="eyebrow">explanation</td>
                          <td className="num small dim">{cycle.explanation.source}</td>
                        </tr>
                      </tbody>
                    </table>
                  </div>

                  <div className="note" style={{ marginTop: "var(--space-4)" }}>
                    <strong>
                      {cycle.explanation.source === "llm"
                        ? "Model rationale, explained."
                        : "Model rationale."}
                    </strong>{" "}
                    {cycle.explanation.text || cycle.proposal.rationale}
                  </div>
                </Panel>
              );
            })}
        </div>
      )}

      <p className="small faint" style={{ marginTop: "var(--space-5)" }}>
        The same records are committed to the repository, so this page can be checked
        against the file with <code>git log -p {publishedLedger(deployment)}</code>.{" "}
        <Link href="/policy">What the contract checked on each cycle →</Link>
      </p>

      <div className="section-head" style={{ marginTop: "var(--space-6)" }}>
        <div>
          <div className="eyebrow">read back from both chains · agent/ledger/chain-events.jsonl</div>
          <h1 style={{ marginTop: 4 }}>What the chains recorded</h1>
        </div>
        <div className="row">
          <Badge kind="plain">{chainSummary.cycles} cycles</Badge>
          <Badge kind="ok">{chainSummary.full} full</Badge>
          <Badge kind="clamp">{chainSummary.clamped} clamped</Badge>
          <Badge kind="veto">{chainSummary.vetoed} vetoed</Badge>
        </div>
      </div>

      {chainCycles.length === 0 ? (
        <Panel title="Nothing read back yet">
          <EmptyState title="No chain record">
            <code>scripts/collect-evidence.py</code> reads both chains and writes
            <code>agent/ledger/chain-events.jsonl</code>. Run it to fill this in.
          </EmptyState>
        </Panel>
      ) : (
        <>
          <p className="small dim" style={{ marginBottom: "var(--space-4)" }}>
            The agent&apos;s ledger above is what the agent believes happened. This is what
            the chains say, read straight off them. They agree on every cycle the agent
            answered; this view also shows the cycles the agent did not answer — including
            the one the contract closed on its own.
          </p>
          <div className="table-wrap">
            <table>
              <thead>
                <tr>
                  <th>Cycle</th>
                  <th>Outcome</th>
                  <th>Model → enforced</th>
                  <th>Reason</th>
                  <th>Events on chain</th>
                  <th>Opened</th>
                  <th>Result</th>
                </tr>
              </thead>
              <tbody>
                {chainCycles
                  .slice()
                  .reverse()
                  .map((cycle) => {
                    const evaluated = cycle.evaluated;
                    const resultTx = cycle.rebalanced?.txHash ?? cycle.noTrade?.txHash ?? cycle.rejected?.txHash;
                    const resultExplorer = cycle.rebalanced ? deployment.explorer : deployment.reactive.explorer;
                    const scenario = scenarioForChainCycle(cycle, scenarios);
                    const reason = cycle.rejected
                      ? `refused: ${cycle.rejected.reasonNames.join(", ")}`
                      : cycle.autonomousExit
                        ? `the contract measured ${bpsLabel(cycle.autonomousExit.volBps)} of volatility, over the exit level`
                        : evaluated
                          ? evaluated.clampNames.join(", ") || "none — the model was inside the envelope"
                          : cycle.expired
                            ? cycle.posted
                              ? `expired after ${cycle.expired.waitedSec}s: the proposal arrived after the window closed`
                              : missedText(cycle.cycleId, cycle.expired.waitedSec, outages)
                            : "open";
                    return (
                      <tr key={cycle.cycleId}>
                        <td className="num">{cycle.cycleId}</td>
                        <td>
                          <Badge
                            kind={
                              cycle.rejected || cycle.evaluated?.clampMask === 33
                                ? "veto"
                                : evaluated?.clampMask
                                  ? "clamp"
                                  : cycle.rebalanced
                                    ? "ok"
                                    : "plain"
                            }
                          >
                            {cycle.outcome.replace("_", " ")}
                          </Badge>
                          {scenario ? (
                            <div style={{ marginTop: 6 }}>
                              <Badge kind="veto">{scenarioLabel(scenario)}</Badge>
                            </div>
                          ) : null}
                        </td>
                        <td className="num">
                          {evaluated
                            ? `${bpsPct(evaluated.modelLpShareBps)} → ${bpsPct(evaluated.finalLpShareBps)}`
                            : cycle.posted
                              ? `${bpsPct(cycle.posted.lpShareBps)} → refused`
                              : "—"}
                        </td>
                        <td className="small dim">{reason}</td>
                        <td className="small dim">
                          {[
                            cycle.opened ? "CycleOpened" : null,
                            cycle.requested ? "DecisionRequested" : null,
                            cycle.posted ? "ProposalPosted" : null,
                            cycle.evaluated ? "ProposalEvaluated" : null,
                            cycle.evaluated && cycle.evaluated.clampMask !== 0
                              ? "ProposalClamped"
                              : null,
                            cycle.rejected ? "ProposalRejected" : null,
                            cycle.noTrade ? "NoTrade" : null,
                            cycle.rebalanced ? "Rebalanced" : null,
                            cycle.autonomousExit ? "AutonomousExit" : null,
                            cycle.expired ? "CycleExpired" : null,
                          ]
                            .filter(Boolean)
                            .join(", ") || "—"}
                        </td>
                        <td>
                          {cycle.opened ? (
                            <TxLink
                              href=""
                              hash={cycle.opened.txHash}
                              explorer={deployment.reactive.explorer}
                            />
                          ) : (
                            <span className="faint">—</span>
                          )}
                        </td>
                        <td>
                          {resultTx ? (
                            <TxLink href="" hash={resultTx} explorer={resultExplorer} />
                          ) : cycle.autonomousExit ? (
                            <TxLink
                              href=""
                              hash={cycle.autonomousExit.txHash}
                              explorer={deployment.reactive.explorer}
                            />
                          ) : (
                            <span className="faint">—</span>
                          )}
                          {cycle.rejected && cycle.noTrade ? (
                            <div style={{ marginTop: 6 }}>
                              <TxLink
                                href=""
                                hash={cycle.rejected.txHash}
                                explorer={deployment.reactive.explorer}
                              />
                              <span className="small dim"> · the refusal</span>
                            </div>
                          ) : null}
                        </td>
                      </tr>
                    );
                  })}
              </tbody>
            </table>
          </div>
        </>
      )}
    </>
  );
}
