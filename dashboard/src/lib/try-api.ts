/**
 * The /api/try handler as a plain function, so the route and the live tests run the same
 * code. See src/app/api/try/route.ts for the contract of the endpoint.
 */
import type { Deployment } from "./deployment";
import { parseTryInput } from "./try-input.ts";
import { askEnforcer } from "./try-run.ts";

export const TRY_LABEL =
  "Runs your limits through Helm's deployed enforcer bytecode, fetched from Lasna. Read-only: no transaction is sent, no funds move.";

export async function handleTry(search: URLSearchParams, deployment: Deployment): Promise<{ status: number; body: unknown }> {
  if (search.toString().length > 512) return { status: 414, body: { error: "query too long" } };
  const params: Record<string, string | string[]> = {};
  for (const name of new Set(search.keys())) {
    const values = search.getAll(name);
    params[name] = values.length > 1 ? values : values[0];
  }
  const l = deployment.limits;
  const parsed = parseTryInput(params, {
    lpShareMinBps: l.lpShareMinBps,
    lpShareMaxBps: l.lpShareMaxBps,
    rangeWidthMinBps: l.rangeWidthMinBps,
    rangeWidthMaxBps: l.rangeWidthMaxBps,
    volExitLevelBps: l.volExitLevelBps,
    minTradeBps: l.minTradeBps,
  });
  if (!parsed.ok) return { status: 400, body: { error: "invalid input", errors: parsed.errors } };
  const answer = await askEnforcer(deployment, parsed.input);
  if (!answer.ok) return { status: 503, body: { error: answer.error } };
  return { status: 200, body: { label: TRY_LABEL, input: parsed.input, ...answer } };
}
