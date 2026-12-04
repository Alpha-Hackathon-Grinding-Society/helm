import { readFileSync } from "node:fs";
import { OUTAGES_PATH } from "@/lib/deployment";
import type { OutageWindow } from "@/lib/missed-cycles";

/** The committed outage windows, or an empty list when the build has no copy of them. */
export function readOutageWindows(): OutageWindow[] {
  try {
    return (JSON.parse(readFileSync(OUTAGES_PATH, "utf8")) as { windows: OutageWindow[] }).windows;
  } catch {
    return [];
  }
}
