/**
 * Regression tests for the integration block of the proof bundle.
 *
 * The block answers the question a judge asks first: "is the reactive contract doing real
 * work, or is it bolted on?". It answers it with a join over the chain record — origin,
 * proposal, evaluation, callback — and with the list of subscriptions the enforcer makes.
 *
 * Two things were wrong before this was pinned:
 *
 *   * the join demanded an evaluation, so a cycle the contract *refused* counted as
 *     broken evidence. A refusal is a complete loop: the contract read the proposal,
 *     judged it and said no. The live run had exactly such a cycle (cycle 19, refused as
 *     STALE) and the block reported it as incomplete;
 *   * the subscription topics were a list of strings with no check that they were the
 *     hash of the event signature they claimed to be.
 *
 * Run with `npm test` from `dashboard/`.
 */
import { strict as assert } from "node:assert";
import test from "node:test";

const integrationSpec = "../src/lib/integration.ts";
const integrationModule = await import(integrationSpec);

const { topic0, SUBSCRIPTIONS, buildIntegrationLegs, buildSubscriptions } = integrationModule;

const AGENT = "0x994E360C9bd0863Ef17Bc5Fd23e7dEa1284Da682";
const VAULT = "0x4211cCccaC705Cb185B19669D626Fd2f93122E98";

/** A cycle that was asked, proposed, judged and executed. */
function completeCycle(cycleId: number) {
  return {
    cycleId,
    outcome: "no_trade",
    fullCycle: true,
    requested: { txHash: "0xreq", blockNumber: 100 + cycleId },
    posted: { txHash: "0xpost", blockNumber: 200 + cycleId, proposer: AGENT },
    evaluated: {
      txHash: "0xeval",
      blockNumber: 300 + cycleId,
      modelLpShareBps: 9669,
      finalLpShareBps: 4000,
      modelRangeWidthBps: 4000,
      finalRangeWidthBps: 4000,
      clampMask: 1,
      clampNames: ["LP_ABOVE_MAX"],
      evaluatedAt: 1,
    },
    noTrade: { txHash: "0xnotrade", blockNumber: 400 + cycleId },
  };
}

test("a refused proposal is a complete loop, not broken evidence", () => {
  const refused = {
    cycleId: 19,
    outcome: "rejected",
    fullCycle: true,
    requested: { txHash: "0xreq", blockNumber: 119 },
    posted: { txHash: "0xpost", blockNumber: 219, proposer: AGENT },
    rejected: {
      txHash: "0xrej",
      blockNumber: 319,
      reason: 4,
      reasonNames: ["STALE"],
      proposer: AGENT,
    },
  };
  const legs = buildIntegrationLegs([refused] as never, AGENT);
  assert.equal(legs.length, 1);
  assert.equal(legs[0].complete, true, "a refusal is the contract doing its job");
  assert.equal(legs[0].rejection?.reason, "STALE");
  assert.equal(legs[0].evaluation, null, "a refused proposal was never evaluated");
});

test("a cycle with no proposal is incomplete", () => {
  const askedOnly = {
    cycleId: 18,
    outcome: "expired",
    fullCycle: false,
    requested: { txHash: "0xreq", blockNumber: 118 },
  };
  const legs = buildIntegrationLegs([askedOnly] as never, AGENT);
  assert.equal(legs.length, 0, "an expired cycle is not part of the join");
});

test("a proposal from another address is incomplete", () => {
  const stranger = completeCycle(3);
  stranger.posted.proposer = "0x0000000000000000000000000000000000000001";
  const legs = buildIntegrationLegs([stranger] as never, AGENT);
  assert.equal(legs.length, 1);
  assert.equal(legs[0].complete, false, "a proposal from a stranger is not the agent's proposal");
});

test("the proposer is matched case-insensitively", () => {
  const cycle = completeCycle(4);
  cycle.posted.proposer = AGENT.toLowerCase();
  const legs = buildIntegrationLegs([cycle] as never, AGENT.toLowerCase());
  assert.equal(legs[0].complete, true);
});

test("every subscription topic is the hash of its event signature", () => {
  // Pinned values: if a signature in HelmReactive.sol changes, this fails and the
  // subscription list cannot silently drift away from the contract.
  const expected: Record<string, string> = {
    "Swap(uint256,uint256,uint256)":
      "0x92d941e0c114cd4379ba1e7d068a433f9e84070e2bd5213006935001f2720c3c",
    "FeeRateUpdated(uint256)":
      "0x208f1b468d3d61f0f085e975bd9d04367c930d599642faad06695229f3eadcd8",
    "RateUpdated(uint256,uint256)":
      "0xb38780ddde1f073d91c150de2696f3f7085883648ba21cc5ef01029cb21d1916",
    "ProposalPosted(address,uint256,uint256,uint256,uint256,uint256,uint256)":
      "0xa4b4bd376c8bbb7b0a8e4f7723044b8213f4b8791be68b0d71ef96df37085358",
    "LimitsUpdated(uint256,uint256,uint256,uint256,uint256,uint256,uint256,uint256)":
      "0x45737702d8335377ac156ff953a36efbd2955ac0bbf08dc3b40621c790e6d168",
    "Paused(address,bool)":
      "0xe8699cf681560fd07de85543bd994263f4557bdc5179dd702f256d15fd083e1d",
    "AgentChanged(address,address)":
      "0xb21f1bf0d206b43eb02be4f423c2788a95affbda226125eaecabe3def8ba5c42",
    "PositionSynced(uint256,uint256,uint256,uint256,uint256)":
      "0xf44feb21a9cf03b524d7444b5b30d5b5f578c44b39e27bec5ebd0eb6b36d2bdc",
  };
  for (const signature of Object.keys(expected)) {
    assert.equal(topic0(signature), expected[signature], `topic drift for ${signature}`);
  }
  assert.equal(SUBSCRIPTIONS.length, Object.keys(expected).length);
});

test("the subscription list carries the contract's eight events and the cron tick", () => {
  assert.equal(SUBSCRIPTIONS.length, 8);
  const deployments = {
    lpPool: "0x18191E5e0Ec17F02cAb661B988Ca18B87423A832",
    lendingPool: "0x7567278Bdd40d967991e02464409407c1E8E2caf",
    vault: VAULT,
    reactive: {
      cronTopic: "0xe20b31294d84c3661ddc8f423abb9c70310d0cf172aa2714ead78029b325e3f4",
      systemContract: "0x8888888888888888888888888888888888888888",
    },
  };
  const subscriptions = buildSubscriptions(deployments);
  assert.equal(subscriptions.length, 9);
  assert.equal(subscriptions[0].emitter, deployments.lpPool);
  assert.equal(subscriptions[3].emitter, VAULT);
  const cron = subscriptions[subscriptions.length - 1];
  assert.equal(cron.event, "cron tick");
  assert.equal(cron.topic0, deployments.reactive.cronTopic);
  assert.equal(cron.emitter, deployments.reactive.systemContract);
  for (const subscription of subscriptions.slice(0, 8)) {
    assert.equal(subscription.topic0, topic0(subscription.event));
  }
});
