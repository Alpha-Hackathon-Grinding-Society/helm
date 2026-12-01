/**
 * Regression tests for the verdict labels.
 *
 * The cycle page used to label every on-chain verdict generically ("verdict") and leave the
 * reader to work out which event had produced it. A judge's question is "which transaction,
 * which event?", so the label now names the contract's own event: `ProposalClamped` when the
 * enforcement moved the number, `ProposalEvaluated` when the number was already inside the
 * envelope, `ProposalRejected` when the contract refused the proposal outright.
 *
 * The rule is not cosmetic: `HelmReactive.sol` emits `ProposalClamped` in the same
 * transaction exactly when the clamp mask is non-zero, so a mislabelled cycle is a
 * misreading of the chain.
 *
 * The explorer Helm uses does not know this contract's ABI and prints raw topic0 values
 * instead of event names, so the page also prints the topic. A name is only shown when the
 * topic matches the one the declared signature hashes to: a record with some other topic
 * gets no name rather than a confident wrong one.
 *
 * Run with `npm test` from `dashboard/`.
 */
import { strict as assert } from "node:assert";
import test from "node:test";

const clampsSpec = "../src/lib/clamps.ts";
const clamps = await import(clampsSpec);
const { verdictEventName, verdictTopic, EVENT_TOPICS } = clamps;

test("a rejected proposal names ProposalRejected", () => {
  assert.equal(verdictEventName({ rejected: { reason: 2 } }), "ProposalRejected");
});

test("a judged proposal with a clamp names ProposalClamped", () => {
  assert.equal(verdictEventName({ evaluated: { clampMask: 1 } }), "ProposalClamped");
});

test("the clamp event recorded by the collector wins over the derived name", () => {
  assert.equal(
    verdictEventName({ evaluated: { clampMask: 1 }, clamped: { clampMask: 1 } }),
    "ProposalClamped",
  );
});

test("a judged proposal with a clear mask names ProposalEvaluated", () => {
  assert.equal(verdictEventName({ evaluated: { clampMask: 0 } }), "ProposalEvaluated");
});

test("a cycle with no verdict has no event name", () => {
  assert.equal(verdictEventName({}), null);
});

test("the topic the chain published is shown with the name", () => {
  const chain = { clamped: { clampMask: 1, topic: EVENT_TOPICS.ProposalClamped } };
  assert.equal(verdictEventName(chain), "ProposalClamped");
  assert.equal(verdictTopic(chain), EVENT_TOPICS.ProposalClamped);
});

test("a topic that is not the declared one gets no event name", () => {
  const chain = { clamped: { clampMask: 1, topic: "0x" + "11".repeat(32) } };
  assert.equal(verdictEventName(chain), null);
});

test("a rejected proposal with the wrong topic gets no event name", () => {
  const chain = { rejected: { reason: 4, topic: EVENT_TOPICS.ProposalClamped } };
  assert.equal(verdictEventName(chain), null);
});

test("the topic is compared without caring about case", () => {
  const chain = {
    clamped: { clampMask: 1, topic: EVENT_TOPICS.ProposalClamped.toUpperCase() },
  };
  assert.equal(verdictEventName(chain), "ProposalClamped");
});
