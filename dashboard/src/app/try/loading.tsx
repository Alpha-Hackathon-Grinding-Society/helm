import { Panel } from "@/components/bits";
import { RUNNING_TEXT } from "@/components/run-button";

/** Streamed first while the page runs the contract, so a direct link never shows a blank page. */
export default function Loading() {
  return (
    <>
      <div className="section-head">
        <div>
          <div className="eyebrow">try your own limits</div>
          <h1 style={{ fontSize: 22 }}>What does Helm&apos;s contract do with your limits?</h1>
        </div>
      </div>
      <Panel title="The contract's answer" eyebrow="from the deployed bytecode">
        <p className="small" role="status" aria-live="polite">
          {RUNNING_TEXT}
        </p>
        <p className="tiny dim">Read-only: no transaction is sent, no funds move. Past 8 s you get a real cycle instead.</p>
      </Panel>
    </>
  );
}
