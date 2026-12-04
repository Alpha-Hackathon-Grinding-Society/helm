import { readFileSync } from "node:fs";
import { FORECAST_SIGNIFICANCE_PATH } from "@/lib/deployment";
import type { Significance } from "@/lib/forecast-skill";

/** The committed significance test, or null when the build has no copy of it. */
export function readSignificance(): Significance | null {
  try {
    return JSON.parse(readFileSync(FORECAST_SIGNIFICANCE_PATH, "utf8")) as Significance;
  } catch {
    return null;
  }
}
