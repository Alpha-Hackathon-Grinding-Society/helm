import Link from "next/link";
import {
  loadChainCycles,
  loadCycles,
  loadDeployment,
  loadMetrics,
  loadScenarios,
  ledgerFreshness,
  evidenceFreshness,
  answeredInRecord,
  loadChainSnapshotMeta,
  loadLedgerSnapshotMeta,
  scenarioForChainCycle,
  scenarioLabel,
  type Scenario,
} from "@/lib/deployment";
import { readChainStateWithTimeout } from "@/lib/chain";
import { resolveVerdict, verdictOutcome } from "@/lib/verdict";
import { SplitBar } from "@/components/split-bar";
import { forecastSkillSentence } from "@/lib/forecast-skill";
import { readSignificance } from "@/lib/forecast-skill-file";
import { readHealthReport } from "@/lib/health-cache";
import { AgentBanner } from "@/components/agent-banner";
import { MISSED_LABEL, missedBreakdown } from "@/lib/missed-cycles";
import { readOutageWindows } from "@/lib/missed-cycles-file";
import { ledgerSnapshotLabel } from "@/lib/ledger-snapshot";
import { gradedInRecord } from "@/lib/forecasts-graded";
import {
  AddressLink,
  Badge,
  EmptyState,
  Panel,
  Stat,
  StatusDot,
  TxLink,
  bpsLabel,
  bpsPct,
  count,
  pct,
  timeLabel,
  usd,
} from "@/components/bits";

export const dynamic = "force-dynamic";
export const revalidate = 0;

/** Why the contract refused, in plain English. */
const REFUSAL_PLAIN_ENGLISH: Record<string, string> = {
  UNKNOWN_AGENT:
    "The proposal did not come from the registered agent, so the contract never considered it.",
  CYCLE_MISMATCH:
    "The proposal answered a cycle that was already over. The contract refuses it before it can touch anything, and the vault does not move.",
  STALE:
    "The proposal arrived after the freshness window closed, so its price was already history.",
  NO_LIMITS:
    "The owner had not approved a risk envelope yet, so there was nothing to clamp against.",
  PAUSED: "The vault was paused, so no money could move.",
  REPLAY: "That cycle had already been spent. A cycle id can only be used once.",
  BAD_INPUT:
    "The proposal was malformed, or it was prepared before the cycle opened.",
};

/** Why the contract changed the model's number, in plain English. */
const CLAMP_PLAIN_ENGLISH: Record<string, string> = {  LP_ABOVE_MAX:
    "The model wanted more of the vault in the liquidity position than the owner approved, so the contract cut it back to the owner's maximum.",
  LP_BELOW_MIN:
    "The model wanted less of the vault in the liquidity position than the owner approved, so the contract raised it to the owner's minimum.",
  RANGE_ABOVE_MAX:
    "The model's range was wider than the owner approved, so the contract narrowed it.",
  RANGE_BELOW_MIN:
    "The model's range was narrower than the owner approved, so the contract widened it.",
  VOLATILITY_EXIT:
    "The volatility the contract measured on-chain was over the exit level, so the contract pulled the vault out of the liquidity position without asking the model.",
  ECONOMIC_VETO:
    "The fee flow the contract measured in the pool did not beat the lending rate by the required margin, so the contract kept the vault out of the liquidity position.",
  NO_TRADE:
    "The change was smaller than the minimum trade size, so the contract did nothing.",
};

export default async function OverviewPage() {
  const deployment = await loadDeployment();
  const [cycles, chainCycles, metrics, scenarios, snapshot, snapshotMeta, health] = await Promise.all([
    loadCycles(deployment),
    loadChainCycles(),
    loadMetrics(),
    loadScenarios(),
    readChainStateWithTimeout(deployment),
    loadChainSnapshotMeta(),
    readHealthReport().catch(() => null),
  ]);
  const ledgerSnapshot = await loadLedgerSnapshotMeta();

  const nowMs = snapshot.fetchedAt;
  const freshness = ledgerFreshness(cycles, nowMs);
  const evidence = evidenceFreshness(
    chainCycles,
    snapshot.reactive?.cycleId ?? null,
    snapshotMeta?.generatedAt ?? null,
  );

  const latest = cycles.length > 0 ? cycles[cycles.length - 1] : null;
  // The count of proposals the contract clamped comes from the chain record, not from
  // the agent's ledger: the ledger is missing one evaluation the collector saw, and two
  // pages of the same dashboard must not print two different totals. The chain record
  // holds every proposal the contract judged.
  const clampedOnChain = chainCycles.filter(
    (cycle) => cycle.evaluated && cycle.evaluated.clampMask !== 0,
  ).length;
  // Answered and opened from the same committed record, collected at the same moment.
  // The live enforcer's cycle id is shown in the "Right now" panel, never as this
  // ratio's denominator.
  const answered = answeredInRecord(chainCycles);
  const lastJudgedCycleId = chainCycles.reduce(
    (last, cycle) => (cycle.evaluated ? Math.max(last, cycle.cycleId) : last),
    0,
  );
  // The latest cycle, read from the chain record where the chain record has it. Only a
  // number the chain emitted can be called "enforced", so the agent's expected value is
  // never used as a fallback for a cycle the contract refused or has not judged yet.
  const latestRecord = latest
    ? chainCycles.find((cycle) => cycle.cycleId === latest.cycleId)
    : undefined;
  const chainByCycle = new Map(chainCycles.map((record) => [record.cycleId, record]));
  const latestVerdict = latest ? resolveVerdict(latestRecord, latest.chain) : null;
  const latestFinal = latestVerdict?.enforcedLpShareBps ?? null;
  const latestOutcome = latestVerdict
    ? verdictOutcome(latestVerdict, Boolean(latest?.chain.noTrade))
    : null;
  const vault = snapshot.vault;
  const reactive = snapshot.reactive;
  const forecastSkill = forecastSkillSentence(readSignificance());
  const missed = missedBreakdown(
    chainCycles.filter((cycle) => cycle.expired && !cycle.posted).map((cycle) => cycle.cycleId),
    readOutageWindows(),
  );
  const missedTotal = missed.host + missed.declined + missed.error + missed.undiagnosed;
  const modelStrategy = metrics?.strategies.model;
  const baseline = metrics?.strategies.best_rate_now;

  // The vault holds the money, so the vault is the truth about the position. The
  // enforcer keeps a cache of it, updated only when the vault confirms the move.
  const mirrorAgrees =
    vault && reactive ? vault.currentLpShareBps === reactive.currentLpShareBps : true;

  // A scripted price shock changed what the mock pool is worth. The vault's value
  // carries that effect, and saying so here is the difference between a number and a
  // claim.
  const shocks = scenarios.filter((scenario) => scenario.kind === "price_shock");
  const swaps = scenarios.filter((scenario) => scenario.kind === "market_maker_swap");

  // Two decisions the contract made on chain, for the demo and for a judge: one where
  // it changed the model's number and moved the money, and one where it refused the
  // proposal outright. Both are picked from the chain record, so the page cannot show
  // a decision that did not happen.
  const clampedShowcase = [...chainCycles]
    .reverse()
    .find((cycle) => cycle.clamped && cycle.rebalanced && cycle.rebalanced.action === 0);
  const refusedShowcase = [...chainCycles].reverse().find((cycle) => cycle.rejected);

  return (
    <>
      {health ? <AgentBanner report={health} /> : null}
      <section className="hero">
        <div>
          <div className="pill">
            <span className={`status-dot ${vault && reactive ? "" : "bad"}`} aria-hidden="true" />
            {vault && reactive
              ? `Live on Lasna and Base Sepolia · cycle ${count(reactive.cycleId)}`
              : "A chain did not answer this read"}
          </div>
          <h1 className="hero-title">
            The model proposes. <span>The contract decides.</span>
          </h1>
          <p className="hero-sub">
            Every cycle a neural network writes down how much of the vault should sit in
            the liquidity position. A <strong>Reactive smart contract on Lasna</strong>{" "}
            checks that number against the owner&apos;s limits, refuses anything stale or
            over-sized, and sends what survives to the vault on Base Sepolia. The agent
            never moves money itself.
          </p>
          <div className="row" style={{ marginTop: "var(--space-6)" }}>
            <Link className="button primary" href="/try">
              Try your own limits
            </Link>
            <Link className="button" href="/cycles">
              Cycle log
            </Link>
          </div>
          <div className="hero-meta">
            <span>
              Enforcer{" "}
              <AddressLink address={deployment.reactive.address} explorer={deployment.reactive.explorer} />
            </span>
            <span>
              Vault <AddressLink address={deployment.vault} explorer={deployment.explorer} />
            </span>
            <span>
              Committed record: {count(answered.answered)} of {count(answered.opened)} cycles
              answered, {count(clampedOnChain)} clamped
              {ledgerSnapshot ? ` · agent ledger snapshot: ${ledgerSnapshotLabel(ledgerSnapshot)}` : ""}
            </span>
          </div>
        </div>

        <div className="verdict-card">
          <div className="verdict-head">
            <div>
              <div className="eyebrow">latest cycle in the committed record</div>
              <h2>{latest ? `Cycle ${latest.cycleId}` : "No cycle yet"}</h2>
            </div>
            {latest ? (
              <div className="row">
                <Badge kind={latestOutcome?.kind ?? "plain"}>{latestOutcome?.label ?? "—"}</Badge>
                <TxLink href="" hash={latest.posted.txHash} explorer={deployment.explorer} />
              </div>
            ) : null}
          </div>
          {latest ? (
            <>
              {latestVerdict?.refused ? (
                <div className="note" style={{ marginTop: "var(--space-3)" }}>
                  <strong>Refused before evaluation.</strong> The contract read the
                  proposal and sent it back as{" "}
                  <code>{latestVerdict.refusedNames.join(", ")}</code>. It never judged
                  the number, so there is no enforced figure, no clamp mask and no funds
                  moved.
                </div>
              ) : latestFinal == null ? (
                <div className="note" style={{ marginTop: "var(--space-3)" }}>
                  <strong>No verdict in the record.</strong> The proposal was posted, but
                  the committed chain record holds no evaluation event for it, so there is
                  no enforced figure to show.
                </div>
              ) : (
                <SplitBar
                  modelLpShareBps={latest.proposal.modelAllocationBps}
                  finalLpShareBps={latestFinal}
                  minBps={vault?.limits.lpShareMinBps}
                  maxBps={vault?.limits.lpShareMaxBps}
                  showTicks
                  animate
                  label={`Cycle ${latest.cycleId}`}
                />
              )}
              <p className="verdict-why">
                <span className="faint">The model&apos;s reason: </span>
                {latest.proposal.rationale}
              </p>
            </>
          ) : (
            <EmptyState title="No cycle has run yet">
              The agent writes one line per cycle to <code>{deployment.ledger}</code>.
              Run <code>python -m helm_agent.cli --cycles 12</code> and this page fills in.
            </EmptyState>
          )}
        </div>
      </section>

      <div className="process" aria-label="One cycle, in order">
        <span className="on">Cycle opens on Lasna</span>
        <span className="arrow" aria-hidden="true">→</span>
        <span>vault asks on Base</span>
        <span className="arrow" aria-hidden="true">→</span>
        <span>model proposes</span>
        <span className="arrow" aria-hidden="true">→</span>
        <span className="cut">contract clamps to the owner&apos;s limits</span>
        <span className="arrow" aria-hidden="true">→</span>
        <span>vault moves, or holds</span>
      </div>

      <section className="band paper section" aria-labelledby="how-title">
        <div className="band-head">
          <div className="kicker">How it works</div>
          <h2 id="how-title">The model only writes a number. The contract moves the money.</h2>
          <p>
            Six transactions per cycle, on two chains. The agent&apos;s key can post a
            proposal and nothing else; every move of funds goes through the Reactive
            contract&apos;s callback.
          </p>
        </div>
        <ol className="steps">
          <li className="step">
            <div className="step-top">
              <span>01</span>
              <span>Lasna → Base</span>
            </div>
            <h3>Trigger and ask</h3>
            <p>
              A cron tick on Lasna opens a cycle. The callback proxy asks the vault, which
              reads its own position.
            </p>
            <code>DecisionRequested</code>
          </li>
          <li className="step">
            <div className="step-top">
              <span>02</span>
              <span>Base</span>
            </div>
            <h3>The model proposes</h3>
            <p>
              The agent reads the market and posts a raw split. Its key cannot move funds.
            </p>
            <code>ProposalPosted</code>
          </li>
          <li className="step cut">
            <div className="step-top">
              <span>03</span>
              <span>Lasna</span>
            </div>
            <h3>The contract decides</h3>
            <p>
              The Reactive contract clamps the number to the owner&apos;s envelope, vetoes a
              position whose measured fees do not beat lending, and refuses anything stale.
            </p>
            <code>ProposalEvaluated</code>
          </li>
          <li className="step">
            <div className="step-top">
              <span>04</span>
              <span>Lasna → Base</span>
            </div>
            <h3>Callback and result</h3>
            <p>
              The contract calls the vault through the proxy. The vault moves the position,
              or the contract records that nothing needed to move.
            </p>
            <code>Rebalanced · NoTrade</code>
          </li>
        </ol>
        <p className="pull">
          The agent&apos;s key has never moved funds. The vault accepts money-moving calls
          only from the Reactive callback proxy and the enforcer.
        </p>
      </section>

      <section className="band ink" aria-labelledby="now-title">
        <div className="band-head">
          <div className="kicker">Verified live</div>
          <h2 id="now-title">Running on Lasna and Base Sepolia, right now</h2>
          <p>Read from both chains when this page loaded. Nothing here is cached or typed in.</p>
        </div>

      <section className="section">
        <div className="grid grid-4">
          <Stat
            label="Vault value"
            value={vault ? usd(vault.totalValueUsd / 1e18) : "—"}
            note={
              shocks.length > 0
                ? "includes a scripted price shock — not yield"
                : "Base Sepolia, live"
            }
          />
          <Stat
            label="Current LP share"
            value={vault ? bpsPct(vault.currentLpShareBps) : "—"}
            note={vault ? `range ${bpsPct(vault.currentRangeWidthBps)} · from the vault` : undefined}
          />
          <Stat
            label="Cycles the agent answered"
            value={answered.answered}
            note={
              answered.opened > 0
                ? `of ${answered.opened} opened, committed chain record to cycle ${answered.newestCycleId}`
                : "no committed chain record"
            }
          />
          <Stat
            label="Clamped by contract"
            value={clampedOnChain}
            note="model number changed on chain"
          />
        </div>
      </section>

      {shocks.length > 0 || swaps.length > 0 ? (
        <section className="section">
          <div className="note error">
            <strong>Scripted market.</strong> A testnet has no organic market. The
            operator made the moves below on purpose so the contract would have something
            to measure and react to:{" "}
            {swaps.length > 0
              ? `${swaps.length} market-maker ${
                  swaps.length === 1 ? "swap" : "swaps"
                } gave the mock pool flow,`
              : ""}
            {shocks.length > 0
              ? ` and a ${shocks[0].shockBps?.toLocaleString("en-US")} bps price shock
                  triggered the autonomous exit.`
              : ""}{" "}
            The vault&apos;s value above carries the effect of that shock. It is not
            yield, and no performance number on this site is computed from it.
          </div>
        </section>
      ) : null}

      <section className="section">
        <Panel title="Right now" eyebrow="live chain state">
          {snapshot.errors.length > 0 ? (
            <div className="note error" style={{ marginBottom: "var(--space-3)" }}>
              <strong>Chain read failed.</strong>
              <ul className="plain-list" style={{ marginTop: "var(--space-2)" }}>
                {snapshot.errors.map((error) => (
                  <li key={error}>{error}</li>
                ))}
              </ul>
            </div>
          ) : null}

          {vault ? (
            <dl className="kv">
              <dt>Vault value</dt>
              <dd>{usd(vault.totalValueUsd / 1e18)}</dd>
              <dt>LP / lending</dt>
              <dd>
                {bpsPct(vault.currentLpShareBps)} / {bpsPct(10000 - vault.currentLpShareBps)}
              </dd>
              <dt>Last cycle requested</dt>
              <dd>#{vault.lastRequestedCycleId}</dd>
              <dt>Last proposal judged</dt>
              <dd>{lastJudgedCycleId > 0 ? `#${lastJudgedCycleId}` : "—"}</dd>
              <dt>Last cycle that moved funds</dt>
              <dd>#{vault.lastExecutedCycleId}</dd>
              <dt>Vault</dt>
              <dd>
                <StatusDot state={vault.paused ? "bad" : "live"}>
                  {vault.paused ? "paused" : "running"}
                </StatusDot>
              </dd>
            </dl>
          ) : (
            <EmptyState title="Vault unread">
              Base Sepolia did not answer. The numbers above are not shown rather than
              guessed.
            </EmptyState>
          )}

          {reactive ? (
            <dl className="kv" style={{ marginTop: "var(--space-4)" }}>
              <dt>Enforcer cycle</dt>
              <dd>
                {reactive.cycleId} <span className="faint">(pending {reactive.pendingCycleId})</span>
              </dd>
              <dt>Enforcer&apos;s copy of the position</dt>
              <dd>
                {bpsPct(reactive.currentLpShareBps)}{" "}
                {mirrorAgrees ? (
                  <span className="faint">· agrees with the vault</span>
                ) : (
                  <StatusDot state="warn">· the vault has moved since</StatusDot>
                )}
              </dd>
              <dt>Fee edge</dt>
              <dd>
                {reactive.feeEdgeMeasured ? bpsLabel(reactive.feeEdgeBps) : "not measured"}
              </dd>
              <dt>Forecasts graded</dt>
              <dd>
                {count(gradedInRecord(chainCycles, ledgerSnapshot?.cycles.to))} in the committed record
                {ledgerSnapshot ? ` (${ledgerSnapshotLabel(ledgerSnapshot)})` : ""}{" "}
                <span className="faint">· {count(reactive.gradedForecasts)} on chain now</span>
              </dd>
              {missedTotal ? (
                <>
                  <dt>Cycles missed</dt>
                  <dd>
                    {count(missedTotal)}: {count(missed.host)} {MISSED_LABEL.host} · {count(missed.error)}{" "}
                    {MISSED_LABEL.error} · {count(missed.declined)} {MISSED_LABEL.declined} · {count(missed.undiagnosed)}{" "}
                    {MISSED_LABEL.undiagnosed}{" "}
                    <a href="https://github.com/Alpha-Hackathon-Grinding-Society/helm/blob/main/deployments/outages.json">
                      windows ↗
                    </a>
                  </dd>
                </>
              ) : null}
              {forecastSkill ? (
                <>
                  <dt>Forecast skill</dt>
                  <dd>
                    {forecastSkill}{" "}
                    <a href="https://github.com/Alpha-Hackathon-Grinding-Society/helm/blob/main/docs/FORECAST-SIGNIFICANCE.md">
                      test ↗
                    </a>
                  </dd>
                </>
              ) : null}
              <dt>Enforcer</dt>
              <dd>
                <StatusDot state={reactive.paused ? "bad" : "live"}>
                  {reactive.paused ? "paused" : "running"}
                </StatusDot>
              </dd>
            </dl>
          ) : (
            <EmptyState title="Enforcer unread">
              Reactive Lasna did not answer.
            </EmptyState>
          )}

          <p className="tiny faint" style={{ marginTop: "var(--space-3)" }}>
            The vault holds the money, so its figures are the source of truth. The enforcer
            keeps a copy of the position and updates it only when the vault confirms a move,
            so it can be one cycle behind without either being wrong. &ldquo;Last proposal
            judged&rdquo; comes from the committed chain record.
          </p>

          {freshness.stale ? (
            <div className="note error" style={{ marginTop: "var(--space-3)" }}>
              <strong>
                <StatusDot state="bad">snapshot stale</StatusDot>
              </strong>{" "}
              {cycles.length === 0
                ? "No cycle has been answered yet in the committed ledger."
                : `The last answer in the committed ledger was ${
                    freshness.ageSec != null ? Math.round(freshness.ageSec / 60) : "?"
                  } minutes ago — that is the snapshot's age, not the running agent's.`}{" "}
              This page reads the evidence committed to the repository, not the agent
              process. The contract opens a cycle every 1,000 Lasna blocks — about 17
              minutes — and refuses a proposal that arrives after 600 seconds.{" "}
              {evidence.behindCycles > 0
                ? `The chain has opened ${evidence.behindCycles} more ${
                    evidence.behindCycles === 1 ? "cycle" : "cycles"
                  } since the committed record was written.`
                : ""}
            </div>
          ) : (
            <p className="tiny faint" style={{ marginTop: "var(--space-3)" }}>
              <StatusDot state="live">snapshot fresh</StatusDot> The last answer in the
              committed ledger was{" "}
              {freshness.ageSec != null ? `${Math.round(freshness.ageSec / 60)} minutes` : "a moment"}{" "}
              ago.
              {evidence.behindCycles > 0
                ? ` The committed chain record is ${evidence.behindCycles} cycles behind the chain.`
                : ""}
            </p>
          )}

          <p className="tiny faint" style={{ marginTop: "var(--space-4)" }}>
            Read at {timeLabel(snapshot.fetchedAt)} from {deployment.chain} and{" "}
            {deployment.reactive.network}.
          </p>
        </Panel>
      </section>
      </section>

      <section className="section">
        <Panel
          title="Two decisions the contract made"
          eyebrow="read back off the chain, this run"
        >
          <p className="small dim" style={{ marginBottom: "var(--space-4)" }}>
            The model only ever writes down a number. The contract is the one that
            decides. Here are two of its decisions from this run, with the transactions
            that prove them — one where it changed the model&apos;s number and moved the
            money, and one where it refused the proposal outright.
          </p>
          <div className="grid grid-2">
            {clampedShowcase?.clamped && clampedShowcase.evaluated ? (
              <div className="state" style={{ padding: 0 }}>
                <div className="row" style={{ marginBottom: "var(--space-3)" }}>
                  <Badge kind="clamp">clamped</Badge>
                  <span className="small faint">
                    cycle {clampedShowcase.cycleId} · the contract moved the money
                  </span>
                </div>
                <div className="grid grid-2" style={{ marginBottom: "var(--space-3)" }}>
                  <div>
                    <div className="eyebrow">model asked for</div>
                    <div className="num" style={{ fontSize: 20 }}>
                      {bpsPct(clampedShowcase.evaluated.modelLpShareBps)}
                    </div>
                  </div>
                  <div>
                    <div className="eyebrow">contract allowed</div>
                    <div className="num" style={{ fontSize: 20 }}>
                      {bpsPct(clampedShowcase.evaluated.finalLpShareBps)}
                    </div>
                  </div>
                </div>
                <ul className="plain-list small">
                  {clampedShowcase.clamped.clampNames.map((name) => (
                    <li key={name}>
                      <code>{name}</code> — {CLAMP_PLAIN_ENGLISH[name] ?? name}
                    </li>
                  ))}
                </ul>
                <div className="small dim" style={{ marginTop: "var(--space-3)" }}>
                  The model&apos;s number was a suggestion. The contract&apos;s number is
                  what happened.
                </div>
                <dl className="kv" style={{ marginTop: "var(--space-3)" }}>
                  <dt>
                    <code>ProposalClamped</code> <span className="faint">(Lasna)</span>
                  </dt>
                  <dd>
                    <TxLink
                      href=""
                      hash={clampedShowcase.clamped.txHash}
                      explorer={deployment.reactive.explorer}
                    />
                  </dd>
                  <dt>
                    <code>Rebalanced</code> <span className="faint">(Base Sepolia)</span>
                  </dt>
                  <dd>
                    <TxLink
                      href=""
                      hash={clampedShowcase.rebalanced?.txHash ?? ""}
                      explorer={deployment.explorer}
                    />
                  </dd>
                </dl>
              </div>
            ) : (
              <EmptyState title="No clamped proposal yet">
                The contract has not had to change a number in this run.
              </EmptyState>
            )}

            {refusedShowcase?.rejected ? (
              <div className="state" style={{ padding: 0 }}>
                <div className="row" style={{ marginBottom: "var(--space-3)" }}>
                  <Badge kind="veto">refused</Badge>
                  <span className="small faint">
                    cycle {refusedShowcase.cycleId} · the vault did not move
                  </span>
                </div>
                <div style={{ marginBottom: "var(--space-3)" }}>
                  <div className="eyebrow">the contract said</div>
                  <div className="small" style={{ fontSize: 15 }}>
                    {refusedShowcase.rejected.reasonNames.map((name) => (
                      <span key={name}>
                        <code>{name}</code>{" "}
                        {REFUSAL_PLAIN_ENGLISH[name] ?? name}{" "}
                      </span>
                    ))}
                  </div>
                </div>
                <ul className="plain-list small">
                  <li>
                    The proposal was well-formed and it came from the registered agent.
                    It was still refused, because the contract checks the cycle id and
                    the clock before it checks anything the model wrote.
                  </li>
                </ul>
                <dl className="kv" style={{ marginTop: "var(--space-3)" }}>
                  <dt>
                    <code>ProposalPosted</code> <span className="faint">(Base Sepolia)</span>
                  </dt>
                  <dd>
                    <TxLink
                      href=""
                      hash={
                        refusedShowcase.extraPosted?.[0]?.txHash ??
                        refusedShowcase.posted?.txHash ??
                        ""
                      }
                      explorer={deployment.explorer}
                    />
                  </dd>
                  <dt>
                    <code>ProposalRejected</code>{" "}
                    <span className="faint">(Lasna)</span>
                  </dt>
                  <dd>
                    <TxLink
                      href=""
                      hash={refusedShowcase.rejected.txHash}
                      explorer={deployment.reactive.explorer}
                    />
                  </dd>
                </dl>
              </div>
            ) : (
              <EmptyState title="No refused proposal yet">
                Nothing has been refused in this run.
              </EmptyState>
            )}
          </div>
        </Panel>
      </section>

      <section className="section">
        <Panel
          title="Recent cycles"
          eyebrow={`agent ledger · ${deployment.ledger}`}
          flush
          actions={
            <Link className="button" href="/cycles">
              All cycles
            </Link>
          }
        >
          {cycles.length === 0 ? (
            <EmptyState title="The ledger is empty">
              Every cycle the agent runs is appended to <code>{deployment.ledger}</code>,
              with the decision request, the proposal, the verdict and the transaction
              hashes.
            </EmptyState>
          ) : (
            <div className="table-wrap">
              <table>
                <thead>
                  <tr>
                    <th className="num">#</th>
                    <th>outcome</th>
                    <th className="num">model</th>
                    <th className="num">enforced</th>
                    <th>clamp reasons</th>
                    <th>proposal tx</th>
                    <th className="num">open→post</th>
                  </tr>
                </thead>
                <tbody>
                  {cycles
                    .slice(-6)
                    .reverse()
                    .map((cycle) => {
                      // The same rule as the cycle page: the chain record is the
                      // authority, and a refused proposal has no enforced number. The
                      // agent's expected value is never printed as if the contract had
                      // produced it.
                      const verdict = resolveVerdict(chainByCycle.get(cycle.cycleId), cycle.chain);
                      const outcome = verdictOutcome(verdict, Boolean(cycle.chain.noTrade));
                      const final = verdict.enforcedLpShareBps;
                      const clamped = outcome.kind === "clamp";
                      return (
                        <tr key={cycle.cycleId} data-clamped={clamped ? "true" : "false"}>
                          <td className="num">{cycle.cycleId}</td>
                          <td>
                            <Badge kind={outcome.kind}>{outcome.label}</Badge>
                          </td>
                          <td className="num">{bpsPct(cycle.proposal.modelAllocationBps)}</td>
                          <td className="num">{final == null ? "—" : bpsPct(final)}</td>
                          <td className="small dim">
                            {verdict.refused
                              ? `refused: ${verdict.refusedNames.join(", ")}`
                              : verdict.judged
                                ? verdict.clampNames.join(", ") || "—"
                                : cycle.proposal.expectedClampMaskName.length > 0
                                  ? `expected: ${cycle.proposal.expectedClampMaskName.join(", ")}`
                                  : "—"}
                          </td>
                          <td>
                            <TxLink
                              href=""
                              hash={cycle.posted.txHash}
                              explorer={deployment.explorer}
                            />
                          </td>
                          <td className="num">
                            {cycle.latency?.openToPostMs != null
                              ? `${cycle.latency.openToPostMs}ms`
                              : "—"}
                          </td>
                        </tr>
                      );
                    })}
                </tbody>
              </table>
            </div>
          )}
        </Panel>
      </section>

      <section className="section">
        <Panel
          title="Scripted scenarios"
          eyebrow="deployments/scenarios.json"
          flush
        >
          {scenarios.length === 0 ? (
            <EmptyState title="Nothing scripted">
              No operator-made moves are recorded for this deployment. Every number on
              this page is either live chain state or the agent&apos;s own decision.
            </EmptyState>
          ) : (
            <>
              <div className="panel-body">
                <p className="small dim">
                  A testnet has no organic market. These moves were made by the operator
                  on purpose, so the contract would have something to measure and react
                  to. Each one is a real transaction, and the registry — read by the
                  evidence collector, the claims generator and this page — is the same
                  file, so the labels cannot drift apart.
                </p>
              </div>
              <div className="table-wrap">
                <table>
                  <thead>
                    <tr>
                      <th>What</th>
                      <th>Size</th>
                      <th>Base transaction</th>
                      <th>Contract&apos;s reaction</th>
                      <th>Why</th>
                    </tr>
                  </thead>
                  <tbody>
                    {scenarios.map((scenario) => (
                      <tr key={scenario.id}>
                        <td>
                          <Badge kind="veto">{scenarioLabel(scenario)}</Badge>
                        </td>
                        <td className="num">
                          {scenario.kind === "price_shock"
                            ? `${(scenario.shockBps ?? 0).toLocaleString("en-US")} bps`
                            : scenario.kind === "market_maker_swap"
                              ? `$${(scenario.amountUsd ?? 0).toLocaleString("en-US")}`
                              : scenario.kind === "history_replay"
                                ? `${scenario.bars ?? "?"} real bars, ${scenario.reactions?.length ?? 0} reactions`
                                : `cycle ${scenario.cycleId ?? "?"}`}
                        </td>
                        <td>
                          <TxLink
                            href=""
                            hash={scenario.base?.txHash ?? ""}
                            explorer={deployment.explorer}
                          />
                        </td>
                        <td>
                          {scenario.reactions && scenario.reactions.length > 0 ? (
                            scenario.reactions.map((reaction) => (
                              <div key={`${reaction.chain}-${reaction.txHash}`} className="small">
                                cycle {reaction.cycleId}{" "}
                                <TxLink
                                  href=""
                                  hash={reaction.txHash ?? ""}
                                  explorer={
                                    reaction.chain === "base"
                                      ? deployment.explorer
                                      : deployment.reactive.explorer
                                  }
                                />
                              </div>
                            ))
                          ) : (
                            <TxLink
                              href=""
                              hash={scenario.lasna?.txHash ?? ""}
                              explorer={deployment.reactive.explorer}
                            />
                          )}
                        </td>
                        <td className="small dim">{scenario.note}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </>
          )}
        </Panel>
      </section>

      <section className="section">
        <div className="grid grid-2">
          <Panel title="Backtest headline" eyebrow="Base mainnet history">
            {modelStrategy && baseline ? (
              <>
                <dl className="kv">
                  <dt>Helm model</dt>
                  <dd className={modelStrategy.total_return >= baseline.total_return ? "" : "veto-text"}>
                    {pct(modelStrategy.total_return)}
                  </dd>
                  <dt>Best rate now</dt>
                  <dd>{pct(baseline.total_return)}</dd>
                  <dt>Difference</dt>
                  <dd>
                    {modelStrategy.total_return >= baseline.total_return ? "+" : ""}
                    {pct(modelStrategy.total_return - baseline.total_return)}
                  </dd>
                  <dt>Rebalance cost</dt>
                  <dd>${modelStrategy.rebalance_cost.toFixed(2)}</dd>
                </dl>
                <div className="note" style={{ marginTop: "var(--space-4)" }}>
                  The model is scored against a baseline that holds whichever venue paid
                  more in the last bar. Where Helm loses, it says so — the{" "}
                  <Link href="/backtest">backtest page</Link> spells out the loss.
                </div>
              </>
            ) : (
              <EmptyState title="No backtest yet">
                Run <code>python -m helm_agent.train</code> to produce{" "}
                <code>agent/models/metrics.json</code>.
              </EmptyState>
            )}
          </Panel>

          <Panel title="Deployment" eyebrow="testnet">
            <dl className="kv">
              <dt>Vault</dt>
              <dd>
                <AddressLink address={deployment.vault} explorer={deployment.explorer} />
              </dd>
              <dt>Enforcer</dt>
              <dd>
                <AddressLink
                  address={deployment.reactive.address}
                  explorer={deployment.reactive.explorer}
                />
              </dd>
              <dt>Agent</dt>
              <dd>
                <AddressLink address={deployment.agent} explorer={deployment.explorer} />
              </dd>
              <dt>Callback proxy</dt>
              <dd>
                <AddressLink
                  address={deployment.callbackProxy}
                  explorer={deployment.explorer}
                />
              </dd>
              <dt>Chain</dt>
              <dd>
                {deployment.chain} · {deployment.chainId}
              </dd>
              <dt>Reactive chain</dt>
              <dd>
                {deployment.reactive.network} · {deployment.reactive.chainId}
              </dd>
            </dl>
          </Panel>
        </div>
      </section>
    </>
  );
}
