import type { Metadata } from "next";
import { loadDeployment } from "@/lib/deployment";
import { TRY_FIELDS, parseTryInput, tryQuery } from "@/lib/try-input";
import { askEnforcerWithin, type TryAnswer } from "@/lib/try-run";
import { RunButton } from "@/components/run-button";
import { SplitBar } from "@/components/split-bar";
import { TRY_LABEL as LABEL } from "@/lib/try-api";
import { AddressLink, Badge, Panel, TxLink, bpsPct, count, timeLabel } from "@/components/bits";

export const dynamic = "force-dynamic";
export const maxDuration = 15;

export const metadata: Metadata = {
  title: "Try your limits — Helm",
  description:
    "Runs your limits through Helm's deployed enforcer bytecode, fetched from Lasna. Read-only: no transaction is sent, no funds move.",
};


const FLAG_TEXT: Record<string, string> = {
  LP_ABOVE_MAX: "cut down to your ceiling",
  LP_BELOW_MIN: "raised to your floor",
  RANGE_ABOVE_MAX: "range narrowed to your widest",
  RANGE_BELOW_MIN: "range widened to your narrowest",
  VOLATILITY_EXIT: "volatility the contract measured is above your exit level, so liquidity goes to zero",
  ECONOMIC_VETO: "the fee edge the contract measured does not beat lending by its margin, so liquidity goes to zero",
  STALE: "the answer came after the freshness window closed, so the contract refused it",
};

type SearchParams = Promise<Record<string, string | string[] | undefined>>;

function Outcome({ answer, minBps, maxBps }: { answer: TryAnswer; minBps: number; maxBps: number }) {
  const o = answer.outcome;
  if (o.kind === "refused") {
    return (
      <div className="note error">
        <strong>Refused.</strong> {o.reasons.map((reason) => FLAG_TEXT[reason] ?? reason).join("; ")}. Nothing
        would move.
      </div>
    );
  }
  return (
    <>
    <div style={{ marginBottom: "var(--space-4)" }}>
      <SplitBar
        modelLpShareBps={o.modelLpShareBps}
        finalLpShareBps={o.finalLpShareBps}
        minBps={minBps}
        maxBps={maxBps}
        showTicks
        animate
        label="Your limits, the model's ask and what the contract allowed"
      />
    </div>
    <div className={`note${o.flags.length ? " warn" : ""}`}>
      <strong>
        The model asked for {bpsPct(o.modelLpShareBps, 2)}; the contract allows {bpsPct(o.finalLpShareBps, 2)}
      </strong>{" "}
      at a {bpsPct(o.finalRangeWidthBps, 2)} range.{" "}
      {o.moves
        ? "That is a big enough change from the vault's current position, so the contract would ask the vault to move."
        : "That is within your minimum trade of the vault's current position, so nothing would move."}
      {o.flags.length ? (
        <ul className="plain-list small" style={{ marginTop: "var(--space-2)" }}>
          {o.flags.map((flag) => (
            <li key={flag}>
              <code>{flag}</code>: {FLAG_TEXT[flag] ?? flag}
            </li>
          ))}
        </ul>
      ) : (
        <div className="small dim">No rule had to change the proposal.</div>
      )}
    </div>
    </>
  );
}

export default async function TryPage({ searchParams }: { searchParams: SearchParams }) {
  const deployment = await loadDeployment();
  const params = await searchParams;
  const asked = Object.keys(params).length > 0;
  const l = deployment.limits;
  const parsed = parseTryInput(params, {
    lpShareMinBps: l.lpShareMinBps,
    lpShareMaxBps: l.lpShareMaxBps,
    rangeWidthMinBps: l.rangeWidthMinBps,
    rangeWidthMaxBps: l.rangeWidthMaxBps,
    volExitLevelBps: l.volExitLevelBps,
    minTradeBps: l.minTradeBps,
  });
  const answer = asked && parsed.ok ? await askEnforcerWithin(deployment, parsed.input) : null;
  const input = parsed.input;
  const values: Record<string, number> = { ...input.limits, ...input.proposal };
  const explorer = deployment.reactive.explorer.replace(/\/$/, "");

  return (
    <>
      <div className="section-head">
        <div>
          <div className="eyebrow">try your own limits</div>
          <h1 style={{ marginTop: 4 }}>What does Helm&apos;s contract do with your limits?</h1>
        </div>
      </div>

      <div className="note" style={{ marginBottom: "var(--space-5)" }}>
        <strong>{LABEL}</strong>
        <div className="small dim" style={{ marginTop: "var(--space-2)" }}>
          Enforcer <AddressLink address={deployment.reactive.address} explorer={deployment.reactive.explorer} /> on
          Reactive Lasna (chain {deployment.reactive.chainId}). The page loads the contract&apos;s code and state from
          the latest Lasna block, writes your limits into its storage in memory, and calls <code>react()</code> with a
          proposal the way the Reactive Network would. The result below is the contract&apos;s own events.
        </div>
      </div>

      <section className="grid grid-2">
        <Panel title="Your limits and a sample proposal" eyebrow="100 bps = 1%">
          <form method="get" action="/try" className="envelope-form">
            {TRY_FIELDS.map((field) => (
              <label key={field.param} className="field">
                <span className="field-label">{field.label}</span>
                <span className="field-input">
                  <input
                    type="number"
                    name={field.param}
                    min={0}
                    max={field.max}
                    step={1}
                    inputMode="numeric"
                    defaultValue={values[field.key]}
                    required
                  />
                  <span className="tiny faint">bps</span>
                </span>
                <span className="tiny dim">{field.help}</span>
              </label>
            ))}
            <label className="small" style={{ display: "flex", gap: "var(--space-2)", alignItems: "center" }}>
              <input type="checkbox" name="late" value="1" defaultChecked={input.late} />
              Answer after the freshness window has closed
            </label>
            <div className="row" style={{ marginTop: "var(--space-3)" }}>
              <RunButton />
              <a className="button" href="/try">
                Reset
              </a>
            </div>
            <p className="tiny faint">
              Rejected on the same rules as <code>HelmVault.setLimits</code>. Cooldown and freshness keep the deployed
              values.
            </p>
          </form>
          {!parsed.ok ? (
            <div className="note error" role="alert" style={{ marginTop: "var(--space-4)" }}>
              <strong>The vault would refuse these limits, so the contract was not asked.</strong>
              <ul className="plain-list small">
                {parsed.errors.map((error) => (
                  <li key={error}>{error}</li>
                ))}
              </ul>
            </div>
          ) : null}
        </Panel>

        <Panel title="The contract's answer" eyebrow="from the deployed bytecode">
          {!asked ? (
            <p className="small dim">
              Set your limits and a proposal, then ask. Try a ceiling below the model&apos;s ask to see the clamp, an
              exit level under today&apos;s volatility to see the forced exit, or a late answer to see a refusal.
            </p>
          ) : answer === null ? null : !answer.ok ? (
            <div className="note error" role="alert">
              <strong>No answer this time.</strong> {answer.error}. Nothing was sent anywhere; try again in a moment.
              {answer.fallback ? (
                <p className="small" style={{ marginTop: "var(--space-2)" }}>
                  Meanwhile, the same contract on chain: cycle {answer.fallback.cycleId}, {answer.fallback.rule.toLowerCase()} (
                  <code>{answer.fallback.flag}</code>) — {answer.fallback.what}{" "}
                  <TxLink
                    href=""
                    hash={answer.fallback.links[0].txHash}
                    explorer={answer.fallback.links[0].chain === "reactive" ? deployment.reactive.explorer : deployment.explorer}
                  />
                </p>
              ) : null}
            </div>
          ) : (
            <>
              <Outcome answer={answer} minBps={input.limits.lpShareMinBps} maxBps={input.limits.lpShareMaxBps} />
              <dl className="kv" style={{ marginTop: "var(--space-4)" }}>
                <dt>Computed at</dt>
                <dd>
                  Lasna block{" "}
                  <a className="chain-link" href={`${explorer}/block/${answer.block.number}`} target="_blank" rel="noreferrer">
                    {answer.block.number.toLocaleString("en-US")}
                  </a>{" "}
                  <span className="faint">({timeLabel(answer.block.timestamp)})</span>
                </dd>
                <dt>Enforcer</dt>
                <dd>
                  <AddressLink address={answer.enforcer.address} explorer={answer.enforcer.explorer} />
                </dd>
                <dt>Took</dt>
                <dd>
                  {count(answer.elapsedMs)} ms, {count(answer.reads)} reads from Lasna
                </dd>
              </dl>
              <div className="table-wrap" style={{ marginTop: "var(--space-4)" }}>
                <table>
                  <thead>
                    <tr>
                      <th>event the contract emitted</th>
                      <th>fields</th>
                    </tr>
                  </thead>
                  <tbody>
                    {answer.events.map((event, index) => (
                      <tr key={`${event.name}-${index}`}>
                        <td>
                          <code>{event.name}</code>
                        </td>
                        <td className="tiny dim mono">
                          {Object.entries(event.args)
                            .map(([name, value]) => `${name}=${value}`)
                            .join("  ")}
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </>
          )}
        </Panel>
      </section>

      {answer && answer.ok && answer.evidence.length ? (
        <section className="section">
          <Panel title="The same rule, firing on chain" eyebrow="real cycles, not this page" flush>
            <div className="table-wrap">
              <table>
                <thead>
                  <tr>
                    <th>rule</th>
                    <th>cycle</th>
                    <th>what happened</th>
                    <th>transaction</th>
                  </tr>
                </thead>
                <tbody>
                  {answer.evidence.map(({ flag, rule }) => (
                    <tr key={flag}>
                      <td>
                        <code>{flag}</code>
                      </td>
                      {rule ? (
                        <>
                          <td className="num">{rule.cycleId}</td>
                          <td className="small dim">{rule.what}</td>
                          <td>
                            <TxLink
                              href=""
                              hash={rule.links[0].txHash}
                              explorer={rule.links[0].chain === "reactive" ? deployment.reactive.explorer : deployment.explorer}
                            />
                          </td>
                        </>
                      ) : (
                        <td colSpan={3} className="small dim">
                          This rule has not fired in the live run yet, so there is no on-chain example to link.
                        </td>
                      )}
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </Panel>
        </section>
      ) : null}

      <section className="section">
        <Panel title="Ask from code" eyebrow="same answer, as JSON">
          <pre className="mono small" style={{ whiteSpace: "pre-wrap", wordBreak: "break-all" }}>
            <a href={`/api/try?${tryQuery(input)}`}>{`GET /api/try?${tryQuery(input)}`}</a>
          </pre>
        </Panel>
      </section>
    </>
  );
}
