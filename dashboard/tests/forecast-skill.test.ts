// The one sentence the dashboard may say about forecast skill follows the significance test.
import { strict as assert } from "node:assert";
import test from "node:test";
import { forecastSkillSentence } from "../src/lib/forecast-skill.ts";

const pair = (verdict: string, meanDiffBps = -100, ci: [number, number] = [-300, 50]) => ({ n: 139, meanDiffBps, ci95Bps: ci, verdict });

test("an interval that crosses zero is 'comparable', never a win", () => {
  const s = forecastSkillSentence({ allLower: false, results: { a: pair("not significant"), b: pair("lower", -200, [-400, -10]) } });
  assert.equal(s, "comparable to simple baselines on 139 live forecasts; the difference is not statistically significant");
  assert.ok(!/beat/i.test(s ?? ""));
});

test("a model that is worse says so", () => {
  const s = forecastSkillSentence({ allLower: false, results: { a: pair("higher", 120, [20, 200]) } });
  assert.equal(s, "higher error than a simple baseline on 139 live forecasts");
});

test("only a significant result on every comparison earns 'lower error', with its numbers", () => {
  const s = forecastSkillSentence({ allLower: true, results: { a: pair("lower", -200, [-400, -10]), b: pair("lower", -150, [-300, -40]) } });
  assert.equal(s, "lower error than both baselines (mean difference -200 bps, 95% CI [-400, -10], n=139)");
});

test("no test file means no claim at all", () => {
  assert.equal(forecastSkillSentence(null), null);
});
