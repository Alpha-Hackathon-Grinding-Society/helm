/**
 * Copy the committed artefacts the dashboard reads into `dashboard/data/`.
 *
 * The dashboard has no database and no API: it reads the deployment record, the agent's
 * ledger, the chain-verified cycle record and the backtest metrics from the repository.
 * In a local checkout those files are one directory up. A hosted deployment only gets
 * the dashboard's own directory, so this script copies the same files in before the
 * build, and `src/lib/deployment.ts` looks there first.
 *
 * The copies are build output and are not committed. The source of truth stays in the
 * repository, one copy per file.
 */
import { copyFile, mkdir, readFile, writeFile } from "node:fs/promises";
import path from "node:path";
import { fileURLToPath } from "node:url";

const appRoot = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
const repoRoot = path.resolve(appRoot, "..");
const outDir = path.join(appRoot, "data");
const publicDir = path.join(appRoot, "public");

const files = [
  ["deployments/base-sepolia.json", "base-sepolia.json"],
  ["agent/ledger/chain-events.jsonl", "chain-events.jsonl"],
  ["agent/models/metrics.json", "metrics.json"],
  ["docs/BENCHMARK.md", "BENCHMARK.md"],
  ["docs/FORECAST-SIGNIFICANCE.json", "FORECAST-SIGNIFICANCE.json"],
  ["deployments/scenarios.json", "scenarios.json"],
  ["deployments/outages.json", "outages.json"],
  ["agent/ledger/snapshots/snapshot.json", "ledger-snapshot.json"],
];

await mkdir(outDir, { recursive: true });

for (const [from, to] of files) {
  const source = path.join(repoRoot, from);
  const target = path.join(outDir, to);
  try {
    await copyFile(source, target);
    console.log(`copied ${from} -> data/${to}`);
  } catch (error) {
    // A missing optional file must not fail the build: the dashboard shows an empty
    // state for it and says so on the page.
    console.warn(`skipped ${from}: ${error.message}`);
  }
}

// The agent's ledger is named by the deployment record, not by a filename written down
// twice. A hard-coded name is how the dashboard ended up serving v1's ledger while the
// live run wrote v2's: the copy was silently missing and the page showed nothing.
const deployment = JSON.parse(
  await readFile(path.join(repoRoot, "deployments", "base-sepolia.json"), "utf8"),
);
if (!deployment.ledger) {
  console.error(
    "deployments/base-sepolia.json does not name its ledger; refusing to build a dashboard with no cycle log",
  );
  process.exit(1);
}
try {
  // The chain record is a committed snapshot; the live agent ledger keeps growing after
  // it. Copy only the cycles the snapshot covers, so the published dashboard cannot show
  // an answered count that disagrees with the chain evidence beside it. Newer answers
  // appear at the next collection.
  const chainLines = (await readFile(path.join(repoRoot, "agent", "ledger", "chain-events.jsonl"), "utf8"))
    .split("\n")
    .filter((line) => line.trim());
  const chainIds = new Set(
    chainLines
      .map((line) => JSON.parse(line))
      .filter((record) => typeof record.cycleId === "number")
      .map((record) => record.cycleId),
  );
  // The committed snapshot, when the record names one: the live ledger is never staged.
  const ledgerFile = deployment.ledgerSnapshot ?? deployment.ledger;
  const ledgerLines = (await readFile(path.join(repoRoot, ledgerFile), "utf8"))
    .split("\n")
    .filter((line) => line.trim());
  const covered = ledgerLines.filter((line) => chainIds.has(JSON.parse(line).cycleId));
  await writeFile(path.join(outDir, "cycles.jsonl"), covered.join("\n") + "\n");
  console.log(
    `copied ${ledgerFile} -> data/cycles.jsonl (${covered.length} of ${ledgerLines.length} rows, the rest are newer than the chain snapshot)`,
  );
} catch (error) {
  console.error(`cannot copy ${deployment.ledger}: ${error.message}`);
  process.exit(1);
}

// The demo video is committed once, at `docs/helm-demo.mp4`. The hosted build copies it
// into `public/` so the submission can link to a stable URL instead of to a raw file
// host. The copy is build output; the committed file is the source of truth.
await mkdir(publicDir, { recursive: true });
try {
  await copyFile(
    path.join(repoRoot, "docs", "helm-demo.mp4"),
    path.join(publicDir, "helm-demo.mp4"),
  );
  console.log("copied docs/helm-demo.mp4 -> public/helm-demo.mp4");
} catch (error) {
  console.warn(`skipped docs/helm-demo.mp4: ${error.message}`);
}
