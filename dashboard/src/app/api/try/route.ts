import { NextResponse, type NextRequest } from "next/server";
import { loadDeployment } from "@/lib/deployment";
import { handleTry } from "@/lib/try-api";

export const dynamic = "force-dynamic";
export const maxDuration = 15;

/**
 * GET /api/try?lpMin=0&lpMax=6000&rangeMin=500&rangeMax=4000&volExit=1200&minTrade=1000&ask=9000&range=1000[&late=1]
 *
 * Runs the visitor's limits and sample proposal through Helm's deployed enforcer bytecode,
 * fetched from Lasna, in an in-process EVM. Read-only: no transaction is sent, no funds move.
 * The route holds no key and writes nothing.
 *
 *   200  the contract's own events, decoded, with the block they were computed at
 *   400  invalid input (the vault's setLimits rules, unknown or repeated parameters)
 *   414  query too long
 *   503  Lasna could not be read, or the contract reverted
 *   504  no verdict within 8 s; the body links a real cycle where the same rule fired
 */
export async function GET(request: NextRequest) {
  const { status, body } = await handleTry(request.nextUrl.searchParams, await loadDeployment());
  return NextResponse.json(body, { status, headers: { "cache-control": "no-store" } });
}
