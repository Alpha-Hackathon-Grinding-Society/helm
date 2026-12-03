/**
 * The /api/try handler as a plain function, so the route and the live tests run the same
 * code. See src/app/api/try/route.ts for the contract of the endpoint.
 */
import type { Deployment } from "./deployment";
import { parseTryInput } from "./try-input.ts";
import { askEnforcerWithin } from "./try-run.ts";

export const TRY_LABEL =
  "Runs your limits through Helm's deployed enforcer bytecode, fetched from Lasna. Read-only: no transaction is sent, no funds move.";

// When this function instance started, and how many runs it has served. `instance.fresh` in
// the response says whether a request was the first one on a new instance (a cold start),
// so latency can be attributed rather than guessed.
const BOOTED_AT = Date.now();
let served = 0;

export async function handleTry(
  search: URLSearchParams,
  deployment: Deployment,
  ask: (deployment: Deployment, input: import("./try-input.ts").TryInput) => ReturnType<typeof askEnforcerWithin> = askEnforcerWithin,
): Promise<{ status: number; body: unknown }> {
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
  served += 1;
  const instance = { fresh: served === 1, ageMs: Date.now() - BOOTED_AT };
  const answer = await ask(deployment, parsed.input);
  if (!answer.ok && answer.timedOut) {
    return { status: 504, body: { error: answer.error, timedOut: true, fallback: answer.fallback, instance } };
  }
  if (!answer.ok) return { status: 503, body: { error: answer.error, instance } };
  return { status: 200, body: { label: TRY_LABEL, input: parsed.input, ...answer, instance } };
}
