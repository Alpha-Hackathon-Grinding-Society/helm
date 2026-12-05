import { NextResponse } from "next/server";
import { readHealthReport } from "@/lib/health-cache";
import { buildCommit } from "@/lib/build-info";

export const dynamic = "force-dynamic";

/**
 * Is the agent answering, and what share of the last 24 hours' cycles did it answer? Read from
 * Base Sepolia (ProposalPosted against DecisionRequested), cached for five minutes. `commit` is
 * the Git commit this deployment was built from.
 */
export async function GET() {
  const report = await readHealthReport();
  return NextResponse.json({ ...report, commit: buildCommit() }, { headers: { "cache-control": "no-store" } });
}
