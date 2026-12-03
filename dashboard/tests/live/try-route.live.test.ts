/**
 * Live check (network): /api/try answers fixed inputs with the deployed contract's own
 * verdicts, through the same route handler the page and agents use.
 *
 *   npm run test:live
 */
import { strict as assert } from "node:assert";
import test from "node:test";

import { readFileSync } from "node:fs";
import path from "node:path";

const { handleTry } = (await import("../../src/lib/try-api.ts" as string)) as any;
const deployment = JSON.parse(readFileSync(path.resolve(process.cwd(), "..", "deployments", "base-sepolia.json"), "utf8"));

async function ask(query: string) {
  return handleTry(new URLSearchParams(query), deployment) as Promise<{ status: number; body: any }>;
}

test("a ceiling below the ask is enforced by the contract", { timeout: 60_000 }, async () => {
  const { status, body } = await ask("lpMax=2000&ask=9000&range=1000");
  assert.equal(status, 200, JSON.stringify(body));
  assert.equal(body.outcome.kind, "judged");
  assert.ok(body.outcome.flags.includes("LP_ABOVE_MAX"));
  assert.ok(body.outcome.finalLpShareBps <= 2000);
  assert.ok(body.events.some((event: any) => event.name === "ProposalClamped"));
});

test("an exit level under the measured volatility forces liquidity to zero", { timeout: 60_000 }, async () => {
  const { body } = await ask("volExit=1&ask=3000");
  assert.ok(body.outcome.flags.includes("VOLATILITY_EXIT"), JSON.stringify(body.outcome));
  assert.equal(body.outcome.finalLpShareBps, 0);
});

test("a late answer is refused as STALE", { timeout: 60_000 }, async () => {
  const { body } = await ask("late=1");
  assert.equal(body.outcome.kind, "refused", JSON.stringify(body.outcome));
  assert.deepEqual(body.outcome.reasons, ["STALE"]);
  assert.equal(body.evidence[0].rule.cycleId, 19);
});

test("bad input never reaches the contract", async () => {
  const { status } = await ask("lpMin=5000&lpMax=4000");
  assert.equal(status, 400);
});
