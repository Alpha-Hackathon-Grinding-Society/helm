/**
 * /try has a hard 8 s ceiling. Past it the visitor gets a plain message and a real cycle where
 * the same contract enforced a limit on chain — never a blank page or a bare error. The
 * enforcer's bytecode is cached per address, so a new block does not refetch it from Lasna.
 */
import { strict as assert } from "node:assert";
import test from "node:test";

const { askEnforcerWithin, fallbackRule, TRY_DEADLINE_MS } = (await import("../src/lib/try-run.ts" as string)) as any;
const { handleTry } = (await import("../src/lib/try-api.ts" as string)) as any;
const { cacheKey } = (await import("../src/lib/enforcer-evm.ts" as string)) as any;

const limits = { lpShareMinBps: 0, lpShareMaxBps: 4000, rangeWidthMinBps: 500, rangeWidthMaxBps: 4000, volExitLevelBps: 1200, minTradeBps: 1000 };
const deployment = { limits } as any;
const never = () => new Promise(() => {});

test("the deadline is 8 s", () => {
  assert.equal(TRY_DEADLINE_MS, 8000);
});

test("a run that does not finish in time returns a real cycle, not an error page", async () => {
  const answer = await askEnforcerWithin(deployment, { late: false }, 30, never);
  assert.equal(answer.ok, false);
  assert.equal(answer.timedOut, true);
  assert.match(answer.error, /did not answer within/);
  assert.equal(answer.fallback.flag, "LP_ABOVE_MAX");
  assert.equal(answer.fallback.cycleId, 7);
  assert.match(answer.fallback.links[0].txHash, /^0x[0-9a-f]{64}$/);
});

test("a late answer that times out links the real stale refusal", () => {
  const rule = fallbackRule({ late: true });
  assert.equal(rule.flag, "STALE");
  assert.equal(rule.cycleId, 19);
});

test("a run that finishes in time is returned unchanged", async () => {
  const done = { ok: true, marker: 1 };
  assert.deepEqual(await askEnforcerWithin(deployment, { late: false }, 1000, async () => done), done);
});

test("the API answers 504 with the fallback cycle when the deadline trips", async () => {
  const { status, body } = await handleTry(new URLSearchParams("lpMax=2000"), deployment, (d: unknown, i: unknown) =>
    askEnforcerWithin(d, i, 30, never),
  );
  assert.equal(status, 504);
  assert.equal(body.timedOut, true);
  assert.equal(body.fallback.cycleId, 7);
  assert.equal(typeof body.instance.fresh, "boolean");
});

test("bytecode is cached per address across blocks; storage stays pinned to its block", () => {
  const a = "0xcc7F393dB71703D3E1124863fC57C9445F0De211";
  assert.equal(cacheKey({ method: "eth_getCode", params: [a, "0x1"] }), cacheKey({ method: "eth_getCode", params: [a.toLowerCase(), "0x2"] }));
  assert.notEqual(
    cacheKey({ method: "eth_getStorageAt", params: [a, "0x5", "0x1"] }),
    cacheKey({ method: "eth_getStorageAt", params: [a, "0x5", "0x2"] }),
  );
  assert.equal(cacheKey({ method: "eth_getStorageAt", params: [a, "0x5", "latest"] }), null);
});
