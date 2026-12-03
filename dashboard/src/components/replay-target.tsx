"use client";

import { useEffect } from "react";

/**
 * A cycle opened by its link (/cycles#cycle-7) plays its own recorded cut once.
 *
 * The cut is a width animation, so it has to start after the page has painted: a pure CSS
 * `:target` rule runs while a long page is still parsing and finishes before anyone sees it.
 * This adds the gauge's `animate` class after hydration, and again when the hash changes.
 */
export function ReplayTarget() {
  useEffect(() => {
    const replay = () => {
      const id = decodeURIComponent(window.location.hash.slice(1));
      if (!id.startsWith("cycle-")) return;
      const gauge = document.getElementById(id)?.querySelector(".gauge");
      if (!gauge) return;
      gauge.classList.remove("animate");
      void (gauge as HTMLElement).offsetWidth; // restart the animation from its first frame
      gauge.classList.add("animate");
    };
    replay();
    window.addEventListener("hashchange", replay);
    return () => window.removeEventListener("hashchange", replay);
  }, []);
  return null;
}
