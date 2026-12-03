import type { CSSProperties } from "react";

/**
 * The verdict gauge: the model's ask, the owner's envelope and what the contract enforced,
 * on one 0–100% liquidity scale.
 *
 * The blue fill is the liquidity position the contract enforced and green is lending. The
 * hatched amber band is the part of the model's number the contract cut — Helm's signature,
 * used wherever the contract overrides the model. The amber flag above the track is the
 * model's ask, the white flag below is the verdict, and the dashed bracket is the owner's
 * envelope.
 *
 * With `animate`, the verdict plays once: the ask lands first, then the contract cuts it
 * down (400 ms). Under prefers-reduced-motion the final state is drawn at once.
 */
export type SplitBarProps = {
  modelLpShareBps: number;
  finalLpShareBps: number;
  minBps?: number;
  maxBps?: number;
  showTicks?: boolean;
  label?: string;
  animate?: boolean;
  compact?: boolean;
};

const clamp = (value: number, low = 0, high = 10000) => Math.min(high, Math.max(low, value));
const pctText = (bps: number) => `${(bps / 100).toFixed(2)}%`;

function edge(bps: number): string {
  if (bps < 1400) return " edge-left";
  if (bps > 8600) return " edge-right";
  return "";
}

export function SplitBar({
  modelLpShareBps,
  finalLpShareBps,
  minBps,
  maxBps,
  showTicks = false,
  label,
  animate = false,
  compact = false,
}: SplitBarProps) {
  const model = clamp(modelLpShareBps);
  const final = clamp(finalLpShareBps);
  const clamped = Math.abs(model - final) >= 1;
  const bandLeft = Math.min(model, final) / 100;
  const bandWidth = Math.abs(model - final) / 100;
  const envelope = showTicks && minBps !== undefined && maxBps !== undefined;

  const description = clamped
    ? `The model proposed ${pctText(model)} liquidity; the contract enforced ${pctText(final)}.`
    : `The contract enforced ${pctText(final)} liquidity, which matches the model's proposal.`;

  const style = { "--ask": `${model / 100}%` } as CSSProperties;

  return (
    <div>
      <div
        className={`gauge${compact ? " compact" : ""}${animate && clamped ? " animate" : ""}`}
        style={style}
      >
        {!compact && clamped ? (
          <div className={`gauge-flag ask${edge(model)}`} style={{ left: `${model / 100}%` }} aria-hidden="true">
            Model asked <b>{pctText(model)}</b>
          </div>
        ) : null}
        <div className="split" role="img" aria-label={label ? `${label}. ${description}` : description}>
          <div className="split-lp" style={{ width: `${final / 100}%` }} />
          <div className="split-lending" style={{ width: `${(10000 - final) / 100}%` }} />
          {clamped ? (
            <div className="split-clamp" style={{ left: `${bandLeft}%`, width: `${bandWidth}%` }} />
          ) : null}
          {envelope ? (
            <div
              className="split-envelope"
              style={{ left: `${minBps! / 100}%`, width: `${Math.max(0, maxBps! - minBps!) / 100}%` }}
            />
          ) : null}
          {clamped ? <div className="split-proposed" style={{ left: `${model / 100}%` }} /> : null}
          <div className="split-final" style={{ left: `${final / 100}%` }} />
        </div>
        {!compact ? (
          <div className={`gauge-flag verdict${edge(final)}`} style={{ left: `${final / 100}%` }} aria-hidden="true">
            {clamped ? "Contract enforced" : "Model and contract agree"} <b>{pctText(final)}</b>
          </div>
        ) : null}
      </div>
      {!compact ? (
        <div className="gauge-scale" aria-hidden="true">
          {[0, 25, 50, 75, 100].map((tick) => (
            <span key={tick} style={{ left: `${tick}%` }}>
              {tick}%
            </span>
          ))}
        </div>
      ) : null}
      <div className="split-legend">
        <span className="legend-key">
          <span className="legend-swatch" style={{ background: "var(--lp-dim)", boxShadow: "inset 0 0 0 1px var(--lp)" }} />
          Liquidity {pctText(final)}
        </span>
        <span className="legend-key">
          <span className="legend-swatch" style={{ background: "var(--lending-dim)", boxShadow: "inset 0 0 0 1px var(--lending)" }} />
          Lending {pctText(10000 - final)}
        </span>
        {clamped ? (
          <span className="legend-key" style={{ color: "var(--clamp)" }}>
            <span className="legend-swatch cut" />
            Cut by the contract {pctText(Math.abs(model - final))}
          </span>
        ) : null}
        {envelope ? (
          <span className="legend-key">
            <span className="legend-swatch" style={{ border: "1px dashed rgba(246,243,236,0.5)" }} />
            Owner&apos;s limits {pctText(minBps!)}–{pctText(maxBps!)}
          </span>
        ) : null}
      </div>
    </div>
  );
}
