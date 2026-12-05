import { test } from "node:test";
import assert from "node:assert/strict";
import { buildCommit } from "../src/lib/build-info.ts";

test("the build commit is the full Git SHA Vercel sets, or null", () => {
  const sha = "aa93d43" + "0".repeat(33);
  assert.equal(buildCommit({ VERCEL_GIT_COMMIT_SHA: sha }), sha);
  assert.equal(buildCommit({}), null);
  assert.equal(buildCommit({ VERCEL_GIT_COMMIT_SHA: "not-a-sha" }), null);
});
