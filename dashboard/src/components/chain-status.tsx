"use client";

import { useEffect, useState } from "react";

type State =
  | { phase: "reading" }
  | { phase: "read"; at: number; lasna: Side; base: Side }
  | { phase: "failed" };

type Side = { ok: boolean; paused: boolean; detail: string };

/**
 * Both chains' status, always visible in the sidebar. It reads `/api/state` once per page
 * load, so the status is the chain's own answer at that moment, never a remembered value.
 */
export function ChainStatus() {
  const [state, setState] = useState<State>({ phase: "reading" });

  useEffect(() => {
    const controller = new AbortController();
    const timer = setTimeout(() => controller.abort(), 12_000);
    fetch("/api/state", { cache: "no-store", signal: controller.signal })
      .then((response) => (response.ok ? response.json() : Promise.reject(response.status)))
      .then((snapshot) => {
        const reactive = snapshot.reactive;
        const vault = snapshot.vault;
        setState({
          phase: "read",
          at: snapshot.fetchedAt,
          lasna: reactive
            ? { ok: true, paused: Boolean(reactive.paused), detail: `cycle ${Number(reactive.cycleId).toLocaleString("en-US")}` }
            : { ok: false, paused: false, detail: "no answer" },
          base: vault
            ? { ok: true, paused: Boolean(vault.paused), detail: vault.paused ? "vault paused" : "vault running" }
            : { ok: false, paused: false, detail: "no answer" },
        });
      })
      .catch(() => setState({ phase: "failed" }))
      .finally(() => clearTimeout(timer));
    return () => {
      clearTimeout(timer);
      controller.abort();
    };
  }, []);

  const item = (name: string, side?: Side) => {
    const dot = !side ? "idle" : !side.ok ? "bad" : side.paused ? "warn" : "";
    return (
      <span className="status">
        <span className={`status-dot ${dot}`} aria-hidden="true" />
        {name} <span className="num">{side ? side.detail : state.phase === "failed" ? "unread" : "reading…"}</span>
      </span>
    );
  };

  return (
    <div
      className="chains"
      role="status"
      aria-label="Chain status"
      title={state.phase === "read" ? `Read ${new Date(state.at).toISOString().slice(11, 19)} UTC from both chains` : undefined}
    >
      {item("Lasna", state.phase === "read" ? state.lasna : undefined)}
      {item("Base", state.phase === "read" ? state.base : undefined)}
    </div>
  );
}
