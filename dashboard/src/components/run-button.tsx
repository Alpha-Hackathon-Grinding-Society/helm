"use client";

import { useEffect, useRef, useState } from "react";

export const RUNNING_TEXT = "Running Helm's deployed enforcer… usually 2–4 s";

/**
 * The /try submit button. The form is a plain GET form, so it works without JavaScript; with
 * it, the button says what is happening while the server runs the contract, instead of a
 * page that looks frozen.
 */
export function RunButton() {
  const ref = useRef<HTMLButtonElement>(null);
  const [running, setRunning] = useState(false);
  useEffect(() => {
    const form = ref.current?.form;
    if (!form) return;
    const onSubmit = () => setRunning(true);
    // A page restored from the back/forward cache must not keep the running label.
    const onShow = () => setRunning(false);
    form.addEventListener("submit", onSubmit);
    window.addEventListener("pageshow", onShow);
    return () => {
      form.removeEventListener("submit", onSubmit);
      window.removeEventListener("pageshow", onShow);
    };
  }, []);
  return (
    <>
      <button ref={ref} type="submit" className="button primary" aria-disabled={running}>
        {running ? RUNNING_TEXT : "Ask the contract"}
      </button>
      <span className="tiny dim" role="status" aria-live="polite">
        {running ? "No transaction is sent. Past 8 s you get a real cycle instead." : ""}
      </span>
    </>
  );
}
