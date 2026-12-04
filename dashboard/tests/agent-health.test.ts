// The agent is flagged down from the chain's record of its proposals, never from its own report.
import { strict as assert } from "node:assert";
import test from "node:test";
import { AGENT_DOWN_AFTER_MIN, agentHealth, agentHealthText } from "../src/lib/agent-health.ts";

const now = 1_800_000_000;

test("a proposal 12 minutes ago is an agent that is answering", () => {
  const h = agentHealth({ cycleId: 532, at: now - 12 * 60 }, now);
  assert.equal(h.status, "answering");
  assert.equal(agentHealthText(h), "answered 12 min ago");
});

test("one skipped cycle is not an outage, two are", () => {
  assert.equal(agentHealth({ cycleId: 531, at: now - 34 * 60 }, now).status, "answering");
  const h = agentHealth({ cycleId: 530, at: now - AGENT_DOWN_AFTER_MIN * 60 }, now);
  assert.equal(h.status, "down");
  assert.equal(agentHealthText(h), `down · no answer for ${AGENT_DOWN_AFTER_MIN} min`);
});

test("no proposal anywhere in the window is down, not unknown", () => {
  const h = agentHealth(null, now);
  assert.equal(h.status, "down");
  assert.equal(agentHealthText(h), `down · no answer in ${AGENT_DOWN_AFTER_MIN} min`);
});
