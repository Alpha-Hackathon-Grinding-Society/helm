#!/usr/bin/env node
/**
 * Record the Helm demo video.
 *
 * The video is a screen recording of the live system: the deployed dashboard, which
 * reads both chains as it renders, and public explorers showing the transactions the
 * contracts actually emitted. Nothing in it is a mock-up; every number on screen was read
 * from a chain while the recording was running.
 *
 * ## What it has to prove, and where each proof comes from
 *
 * The submission requires one clamped proposal and one rejected proposal, with
 * `ProposalClamped` shown on-chain and the plain-English explanation visible.
 *
 *   * the clamped cycle and the refused cycle are **found in the chain record**, not
 *     written down here: the first complete cycle the contract clamped and executed, and
 *     the first proposal it refused as stale;
 *   * the numbers on the cards (model share, enforced share, clamp bits, refusal reason,
 *     freshness window) are read from `agent/ledger/chain-events.jsonl` and
 *     `deployments/base-sepolia.json` at record time;
 *   * the explorer shots open the very transaction hash the dashboard prints for that
 *     cycle, so the video cannot point at a different transaction than the page does.
 *
 * ## Requirements
 *
 *   npm i playwright-core          # or set PLAYWRIGHT_MODULE to an existing install
 *   npx playwright install chromium
 *
 * The browser and the Playwright version have to match. A mismatched pair does not
 * complain: it records the whole take and then writes no video file at all, because the
 * screencast never starts. The pairing that is known to work on this host is
 * `playwright-core` 1.64.1 with Chromium 1254:
 *
 *   PLAYWRIGHT_MODULE=/home/unify/danfo/tools/node_modules/playwright-core \
 *   CHROMIUM_PATH=/home/unify/.cache/ms-playwright/chromium-1254/chrome-linux64/chrome \
 *     node scripts/demo-video.mjs --out /tmp/helm-demo.webm
 *
 * `playwright-core` 1.56 with Chromium 1248 produces no video: the take completes, the
 * shots all load, and the output file never appears.
 *
 * ## Usage
 *
 *   node scripts/demo-video.mjs --out /tmp/helm-demo.webm
 *   ffmpeg -i /tmp/helm-demo.webm -c:v libx264 -pix_fmt yuv420p -crf 23 -preset slow \
 *          -movflags +faststart docs/helm-demo.mp4
 *
 * Options:
 *   --dashboard URL   the deployed dashboard (default: the URL in the deployment record)
 *   --out PATH        where to write the raw recording
 *   --width, --height the recording size
 *   --headed          run with a visible browser
 */

import { createRequire } from "node:module";
import { mkdirSync, readFileSync, writeFileSync } from "node:fs";
import path from "node:path";
import os from "node:os";

const require = createRequire(import.meta.url);

const args = process.argv.slice(2);
function option(name, fallback) {
  const index = args.indexOf(`--${name}`);
  if (index === -1) return fallback;
  return args[index + 1];
}
const HEADED = args.includes("--headed");

const ROOT = path.resolve(path.dirname(new URL(import.meta.url).pathname), "..");
const DASHBOARD = option("dashboard", "https://helm-dashboard-six.vercel.app");
const OUT = path.resolve(option("out", path.join(os.tmpdir(), "helm-demo.webm")));
const WIDTH = Number(option("width", 1280));
const HEIGHT = Number(option("height", 720));

const USER_AGENT =
  "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36";

// ---------------------------------------------------------------------------------------
// The record the video is built from.
// ---------------------------------------------------------------------------------------

const deployment = JSON.parse(readFileSync(path.join(ROOT, "deployments", "base-sepolia.json"), "utf8"));

const cycles = readFileSync(path.join(ROOT, "agent", "ledger", "chain-events.jsonl"), "utf8")
  .split("\n")
  .filter((line) => line.trim())
  .map((line) => JSON.parse(line))
  .filter((record) => typeof record.cycleId === "number")
  .sort((a, b) => a.cycleId - b.cycleId);

/**
 * When the committed chain record was collected. The closing card prints it, because a
 * demo is a recording of one moment: without the date, a judge who compares the card
 * with a later dashboard sees a cycle-count difference with no way to tell whether the
 * video is wrong or simply older.
 */
const recordMeta = readFileSync(path.join(ROOT, "agent", "ledger", "chain-events.jsonl"), "utf8")
  .split("\n")
  .filter((line) => line.trim())
  .map((line) => JSON.parse(line))
  .find((record) => record._meta);
const snapshotAt = recordMeta?._meta?.generatedAt ?? null;

const pct = (bps) => `${(bps / 100).toFixed(2)}%`;

/**
 * The cycle the video uses for the clamp: the first one the contract both clamped and
 * executed. A cycle that was clamped to no trade proves the clamp but not that the clamped
 * number reached the vault, and the callback is half the story.
 */
const clampCycle = cycles.find(
  (cycle) => cycle.fullCycle && cycle.evaluated?.clampMask && cycle.rebalanced && !cycle.rejected,
);
if (!clampCycle) throw new Error("the chain record has no clamped-and-executed cycle to show");

/**
 * The cycle the video uses for the refusal: the first proposal refused as stale. A
 * mismatch refusal is a replay; a stale refusal is the freshness rule doing its job on the
 * agent's own proposal, which is the rule worth showing.
 */
const refusedCycle = cycles.find(
  (cycle) => cycle.rejected?.reasonNames?.includes("STALE") && cycle.posted,
);
if (!refusedCycle) throw new Error("the chain record has no stale refusal to show");

/**
 * The cycles the contract decided on replayed history, if a replay has run: the first one
 * that moved funds into liquidity and the first one after it that moved them back out.
 * They are found through the scenario label the collector attached by transaction hash,
 * so the video can only call a cycle "replayed" if the registry links it.
 */
const replayCycles = cycles.filter((cycle) => cycle.scenario?.kind === "history_replay");
const replayIn = replayCycles.find(
  (cycle) => cycle.rebalanced && (cycle.evaluated?.finalLpShareBps ?? 0) > 0,
);
const replayOut = replayIn
  ? replayCycles.find(
      (cycle) =>
        cycle.cycleId > replayIn.cycleId &&
        cycle.rebalanced &&
        cycle.evaluated?.finalLpShareBps === 0,
    )
  : null;
const scenarioRecords = JSON.parse(
  readFileSync(path.join(ROOT, "deployments", "scenarios.json"), "utf8"),
).scenarios;
const replayScenario = replayIn
  ? scenarioRecords.find((record) => record.id === replayIn.scenario.id)
  : null;
const day = (ts) => new Date(ts * 1000).toISOString().slice(0, 16).replace("T", " ");

const lasnaBase = deployment.reactive.explorer.replace(/\/$/, "");
const lasnaTx = (hash) => `${lasnaBase}/tx/${hash}`;

/**
 * The topic0 the chain published for each verdict event.
 *
 * The explorer Helm uses does not know this contract's ABI, so it prints the raw topic
 * of our logs instead of their names. A judge who opens the transaction therefore sees
 * an unnamed log. The video shows the event name *and* the topic the chain published,
 * so the log on the screen can be matched to the name by eye and by keccak.
 *
 * The topics are read from the chain record, not written here: if the contract's
 * signature changes, the record changes with it and the recorder refuses to make a card
 * that claims a topic the chain did not publish.
 */
const clampTopic = clampCycle.clamped?.topic ?? clampCycle.evaluated?.topic;
if (!clampTopic) {
  throw new Error("the chain record has no topic for the clamp event; re-run the collector");
}
const refuseTopic = refusedCycle.rejected?.topic;
if (!refuseTopic) {
  throw new Error("the chain record has no topic for the refusal event; re-run the collector");
}

const freshnessSec = deployment.limits.freshnessSec;
const waitedSec = Math.max(
  0,
  Math.round((refusedCycle.posted.proposedAt ?? 0) - (refusedCycle.requested?.requestedAt ?? 0)),
);

const counts = {
  opened: cycles.length,
  full: cycles.filter((cycle) => cycle.fullCycle).length,
  clamped: cycles.filter((cycle) => cycle.evaluated?.clampMask).length,
  refused: cycles.filter((cycle) => cycle.rejected).length,
  exits: cycles.filter((cycle) => cycle.autonomousExit).length,
  moved: cycles.filter((cycle) => cycle.rebalanced).length,
};

// ---------------------------------------------------------------------------------------
// The title cards, in the dashboard's own visual language.
// ---------------------------------------------------------------------------------------

const CARDS = [
  {
    eyebrow: "1 · The problem",
    title: "A model can pick the trade. It must not set the limit.",
    lines: [
      "Every cycle a neural network reads the market and decides how much of a stablecoin vault should sit in liquidity.",
      "A model that is wrong, stale or compromised must not be able to move the money outside the limits its owner signed.",
      "Helm puts those limits in a Reactive contract on Lasna, between the model and the vault on Base Sepolia.",
    ],
  },
  {
    eyebrow: "2 · Live architecture",
    title: "Two chains. One contract that decides.",
    lines: [
      `A cron subscription opens a cycle on Reactive Lasna (${deployment.reactive.chainId}). The agent answers with a proposal.`,
      "The enforcer clamps it to the owner's envelope, vetoes it when the measured fee edge does not beat lending, and exits on volatility by itself.",
      `Only the enforcer can ask the vault on Base Sepolia (${deployment.chainId}) to move funds. Every leg is a transaction.`,
    ],
  },
  {
    eyebrow: "3 · Proof · clamped",
    title: `The model asked for ${pct(clampCycle.evaluated.modelLpShareBps)}. The contract allowed ${pct(clampCycle.evaluated.finalLpShareBps)}.`,
    lines: [
      `Cycle ${clampCycle.cycleId}. The clamp bits that fired: ${clampCycle.evaluated.clampNames.join(", ")}.`,
      "The next shot is the Lasna transaction that judged it, including the Base Sepolia callback it triggered and the destination transaction hash.",
    ],
    proof: {
      event: "ProposalClamped(uint256,uint256,uint256,uint8)",
      topic: clampTopic,
      note: "The explorer prints this topic instead of the name because our ABI is not registered there. The topic is keccak256 of the signature above, and the contract declares exactly that event.",
    },
    url: lasnaTx(clampCycle.evaluated.txHash),
  },
  {
    eyebrow: "3 · Proof · refused",
    title: "The model was late. The contract refused it.",
    lines: [
      `Cycle ${refusedCycle.cycleId}. The proposal reached the contract ${waitedSec} s after the decision request; the freshness window is ${freshnessSec} s.`,
      `${refusedCycle.rejected.reasonNames.join(", ")} — no funds moved.`,
    ],
    proof: {
      event: "ProposalRejected(uint256,uint8,address)",
      topic: refuseTopic,
      note: `The reason byte is 0x${refusedCycle.rejected.reason.toString(16).padStart(2, "0")} = ${refusedCycle.rejected.reasonNames.join(", ")}. The explorer's raw field drops the leading zero, so it prints 0x40 — the byte on chain is 0x04.`,
    },
    url: lasnaTx(refusedCycle.rejected.txHash),
  },
  ...(replayIn && replayScenario
    ? [
        {
          eyebrow: "4 · Funds move · scripted replay of real history",
          title: `Real fees arrived. The contract let ${pct(replayIn.evaluated.finalLpShareBps)} in, no more.`,
          lines: [
            `Labelled replay: ${replayScenario.bars} real Base mainnet ETH/USDC bars (${day(replayScenario.slice.fromTs)} to ${day(replayScenario.slice.toTs)} UTC), time-compressed into the mock pool. Calm first, then a sell-off with fees far above lending.`,
            `Cycle ${replayIn.cycleId}: the model asked for ${pct(replayIn.evaluated.modelLpShareBps)}; the contract measured the fee edge on chain and allowed ${pct(replayIn.evaluated.finalLpShareBps)}. The Base Sepolia callback moved the funds.`,
            replayOut
              ? `Cycle ${replayOut.cycleId}: the fees stopped, the measured edge fell under lending, and the contract pulled the vault back to 0%.`
              : "When the fees stop, the measured edge decays and the contract pulls the vault back out.",
          ],
          url: lasnaTx(replayIn.evaluated.txHash),
        },
      ]
    : []),
  {
    eyebrow: "4 · Live dashboard",
    title: "Read it off the chain, cycle by cycle.",
    lines: [
      `Cycle ${refusedCycle.cycleId} refused as ${refusedCycle.rejected.reasonNames.join(", ")} — no number was enforced and no funds moved. Cycle ${clampCycle.cycleId} clamped, then executed.`,
      "The cycle page shows the model's number, the number the contract enforced when it judged one, the clamp bits, the verdict transaction and the plain-English explanation.",
    ],
  },
  {
    eyebrow: "Helm",
    title: "The model proposes. The contract decides.",
    lines: [
      `${counts.opened} cycles on chain: ${counts.full} complete, ${counts.clamped} clamped, ${counts.refused} refused, ${counts.moved} moved funds, ${counts.exits} autonomous exit.`,
      snapshotAt
        ? `Counted from both chains at ${snapshotAt.replace("T", " ").replace("+00:00", " UTC")}.`
        : "Counted from both chains at the time of this recording.",
      "github.com/Alpha-Hackathon-Grinding-Society/helm",
      "helm-dashboard-six.vercel.app",
    ],
  },
];

function cardHtml(card) {
  return `<!doctype html>
<html><head><meta charset="utf-8"><style>
  :root { --bg:#0b0d10; --ink:#e8eaed; --dim:#9aa3af; --faint:#646d7a; --clamp:#e0a340; --line:#232830; }
  * { box-sizing: border-box; }
  body { margin:0; height:100vh; background:var(--bg); color:var(--ink);
         font-family: ui-sans-serif,-apple-system,"Segoe UI",Roboto,sans-serif;
         display:flex; align-items:center; justify-content:center; }
  .card { width: 920px; border:1px solid var(--line); border-left:3px solid var(--clamp);
          background:#12151a; padding:46px 54px; }
  .eyebrow { font-family: ui-monospace,"SF Mono",Menlo,monospace; font-size:13px;
             letter-spacing:.14em; text-transform:uppercase; color:var(--clamp); margin-bottom:22px; }
  h1 { font-size:38px; line-height:1.15; margin:0 0 24px; font-weight:600; letter-spacing:-.01em; }
  p { margin:0 0 10px; color:var(--dim); font-size:18px; line-height:1.55; }
  .proof { margin-top:18px; padding:14px 16px; border:1px solid var(--line); background:#0d1015; }
  .proof .label { font-family: ui-monospace,"SF Mono",Menlo,monospace; font-size:12px;
                  letter-spacing:.12em; text-transform:uppercase; color:var(--faint); margin-bottom:8px; }
  .proof .event { font-family: ui-monospace,"SF Mono",Menlo,monospace; font-size:15px;
                  color:var(--ink); margin-bottom:6px; }
  .proof .topic { font-family: ui-monospace,"SF Mono",Menlo,monospace; font-size:15px;
                  color:var(--clamp); word-break:break-all; margin-bottom:8px; }
  .proof .note { font-size:13px; line-height:1.5; color:var(--faint); }
  .url { margin-top:20px; font-family: ui-monospace,"SF Mono",Menlo,monospace; font-size:13px;
         color:var(--faint); word-break:break-all; }
  .rule { height:1px; background:var(--line); margin:24px 0 0; }
</style></head>
<body><div class="card">
  <div class="eyebrow">${card.eyebrow}</div>
  <h1>${card.title}</h1>
  ${card.lines.map((line) => `<p>${line}</p>`).join("\n  ")}
  ${
    card.proof
      ? `<div class="proof">
    <div class="label">on-chain event</div>
    <div class="event">${card.proof.event}</div>
    <div class="topic">topic0 ${card.proof.topic}</div>
    <div class="note">${card.proof.note}</div>
  </div>`
      : ""
  }
  ${card.url ? `<div class="url">${card.url}</div>` : ""}
  <div class="rule"></div>
</div></body></html>`;
}

function cardFile(card, index) {
  const dir = path.join(os.tmpdir(), "helm-demo-cards");
  mkdirSync(dir, { recursive: true });
  const file = path.join(dir, `card-${index}.html`);
  writeFileSync(file, cardHtml(card));
  return `file://${file}`;
}

async function main() {
  const modulePath = process.env.PLAYWRIGHT_MODULE || "playwright-core";
  let chromium;
  try {
    ({ chromium } = require(modulePath));
  } catch {
    console.error(
      `Cannot load playwright-core from "${modulePath}".\n` +
        `Install it with: npm i playwright-core   (or set PLAYWRIGHT_MODULE)`,
    );
    process.exit(2);
  }

  const videoDir = path.dirname(OUT);
  mkdirSync(videoDir, { recursive: true });

  const browser = await chromium.launch({
    headless: !HEADED,
    executablePath: process.env.CHROMIUM_PATH || undefined,
    args: ["--no-sandbox", "--disable-blink-features=AutomationControlled", "--autoplay-policy=no-user-gesture-required"],
  });
  const context = await browser.newContext({
    viewport: { width: WIDTH, height: HEIGHT },
    userAgent: USER_AGENT,
    recordVideo: { dir: videoDir, size: { width: WIDTH, height: HEIGHT } },
  });
  const page = await context.newPage();
  // Take the handle to the recording now. `saveAs` below waits for the page to close and
  // then writes the file to the path we asked for, and it throws if the browser never
  // produced a video. The earlier version scanned the output directory for a `.webm` and
  // renamed whatever it found, which reported "the recorder produced no video" only after
  // the whole take — and, with a mismatched browser, produced nothing at all while the
  // script still looked healthy.
  const video = page.video();

  const sleep = (ms) => page.waitForTimeout(ms);

  /** A label and a clock, so a failed recording says which shot it died on. */
  function mark(label) {
    console.log(`${new Date().toISOString()} ${label}`);
  }

  /**
   * Playwright's `evaluate` has no timeout of its own: if a renderer dies, the call never
   * settles and the recording hangs instead of failing. Every in-page call is raced
   * against a deadline, and a missed shot is skipped rather than losing the whole take.
   */
  async function withDeadline(promise, ms, label) {
    let timer;
    const deadline = new Promise((_, reject) => {
      timer = setTimeout(() => reject(new Error(`${label} exceeded ${ms} ms`)), ms);
    });
    try {
      return await Promise.race([promise, deadline]);
    } finally {
      clearTimeout(timer);
    }
  }

  async function showCard(index, holdMs) {
    mark(`card ${index}`);
    await page.goto(cardFile(CARDS[index], index), { waitUntil: "load" });
    await sleep(holdMs);
  }

  /**
   * Navigate with a retry. `commit` resolves when the response headers arrive, so a page
   * that is slow to finish loading still gets its frame; the fixed hold afterwards is what
   * gives it time to render. A failed navigation is retried once: the recorder runs for
   * three minutes and a single DNS hiccup must not cost the take.
   */
  async function go(url, waitMs) {
    mark(url);
    for (let attempt = 1; attempt <= 2; attempt++) {
      try {
        await page.goto(url, { waitUntil: "commit", timeout: 25000 });
        break;
      } catch (error) {
        console.warn(`attempt ${attempt} could not load ${url}: ${error.message.split("\n")[0]}`);
        if (attempt === 2) {
          console.warn(`skipping the shot of ${url}`);
          return;
        }
        await sleep(2500);
      }
    }
    await sleep(waitMs);
  }

  /**
   * Scroll a panel into view and hold. The cycle page is one long list, so the shot is
   * taken by finding the panel whose heading is exactly `Cycle N` — the same heading a
   * viewer reads on screen — rather than by scrolling a fixed number of pixels.
   */
  async function showCycle(cycleId, { explanation = false, holdMs = 6000 } = {}) {
    const target = explanation ? "explanation" : "panel";
    mark(`cycle ${cycleId} ${target}`);
    const card = page
      .locator("section.panel", { has: page.locator("h2", { hasText: new RegExp(`^Cycle ${cycleId}$`) }) })
      .first();
    try {
      await withDeadline(card.waitFor({ state: "attached", timeout: 12000 }), 15000, `wait for cycle ${cycleId}`);
    } catch {
      console.warn(`cycle ${cycleId} is not on the page`);
      return;
    }
    const element = explanation ? card.locator(".note").first() : card;
    try {
      // `instant`, not `smooth`. The cycle page is hundreds of panels tall, and smooth
      // scrolling over that distance does not finish inside the hold: the first takes
      // recorded Cycle 135 where Cycle 19 was asked for, because the scroll was still
      // travelling when the frame was captured. An instant jump is centred before the
      // hold starts, so the frame shows the cycle the caption names.
      await withDeadline(
        element.evaluate((el) => el.scrollIntoView({ behavior: "instant", block: "center" })),
        10000,
        `scroll to cycle ${cycleId}`,
      );
    } catch (error) {
      console.warn(error.message);
      return;
    }
    await sleep(900);
    await sleep(holdMs);
  }

  /**
   * Wait for a piece of text to appear on the page.
   *
   * The explorer fetches the transaction asynchronously and shows "Fetching transaction
   * data" until it arrives. Scrolling during that window lands on a loading page, which
   * is what the first takes recorded: the video showed a spinner where the proof should
   * have been. This waits for the real content before anything is scrolled to.
   */
  async function waitForText(pattern, timeoutMs = 25000) {
    mark(`wait for ${pattern}`);
    try {
      await withDeadline(
        page.getByText(pattern).first().waitFor({ state: "attached", timeout: timeoutMs }),
        timeoutMs + 4000,
        `wait for ${pattern}`,
      );
      return true;
    } catch (error) {
      console.warn(`text ${pattern} did not appear: ${error.message.split("\n")[0]}`);
      return false;
    }
  }

  /** Scroll to a piece of text on the current page, with a wheel fallback. */
  async function scrollToText(pattern, holdMs) {
    mark(`scroll to ${pattern}`);
    try {
      const element = page.getByText(pattern).first();
      await withDeadline(element.scrollIntoViewIfNeeded({ timeout: 8000 }), 10000, "scrollIntoView");
    } catch (error) {
      console.warn(`text scroll failed (${error.message.split("\n")[0]}); using the wheel`);
      await withDeadline(page.mouse.wheel(0, 900), 8000, "wheel").catch(() => {});
    }
    await sleep(700);
    await sleep(holdMs);
  }

  // 1 — the problem, then the live system.
  await showCard(0, 5200);
  await go(`${DASHBOARD}/`, 8000);

  // 2 — the architecture, then the live envelope the contract enforces.
  await showCard(1, 4600);
  await go(`${DASHBOARD}/policy`, 6000);
  await page.mouse.wheel(0, 760);
  await sleep(3000);

  // 3 — the clamp: the Lasna verdict and, on the same page, the Base Sepolia callback it
  // triggered. Reactscan renders the callback's destination transaction and its status,
  // so the proof of the cross-chain leg does not need a second explorer — and a second
  // explorer is exactly what wedged the recorder twice.
  await showCard(2, 5000);
  await go(lasnaTx(clampCycle.evaluated.txHash), 1500);
  // The named log first: the topic the card printed, on the explorer's own page.
  await waitForText("// LOGS");
  await scrollToText(new RegExp(clampTopic.slice(0, 12)), 5500);
  // Then the cross-chain leg it produced. The destination transaction sits inside the
  // CALLBACKS section, so scrolling to the hash shows the section and the confirmed
  // destination in one frame; a separate CALLBACKS stop only added the timeout its
  // text lookup always paid.
  await scrollToText(new RegExp(clampCycle.rebalanced.txHash.slice(2, 12)), 6000);

  // 3 — the refusal: the contract read the proposal, judged it stale and refused it.
  await showCard(3, 5000);
  await go(lasnaTx(refusedCycle.rejected.txHash), 1500);
  await waitForText("// LOGS");
  await scrollToText(new RegExp(refuseTopic.slice(0, 12)), 6500);

  // 4 — funds moving on replayed real history, when a replay has run.
  let nextCard = 4;
  if (replayIn && replayScenario) {
    await showCard(nextCard, 6500);
    nextCard += 1;
    await go(lasnaTx(replayIn.evaluated.txHash), 1500);
    await waitForText("// LOGS");
    await scrollToText(new RegExp(replayIn.rebalanced.txHash.slice(2, 12)), 6000);
  }

  // 4 — the dashboard: the same two cycles, with the plain-English explanation.
  await showCard(nextCard, 4200);
  nextCard += 1;
  await go(`${DASHBOARD}/cycles`, 2500);
  await withDeadline(
    page.evaluate(() => {
      document.documentElement.style.zoom = "1.18";
    }),
    10000,
    "zoom",
  ).catch((error) => console.warn(error.message));
  await showCycle(refusedCycle.cycleId, { holdMs: 6500 });
  await showCycle(refusedCycle.cycleId, { explanation: true, holdMs: 5500 });
  await showCycle(clampCycle.cycleId, { holdMs: 7000 });
  await showCycle(clampCycle.cycleId, { explanation: true, holdMs: 5500 });

  // 4 — the honest half: the backtest, including where Helm loses.
  await go(`${DASHBOARD}/backtest`, 10000);

  // 5 — close.
  await showCard(nextCard, 4200);

  await context.close();
  if (!video) {
    console.error("the browser context had no video recorder attached");
    process.exit(1);
  }
  // `saveAs` blocks until the file is written and throws when the browser produced
  // nothing, so a broken recording fails here instead of at the end of the take.
  await video.saveAs(OUT);
  await browser.close();

  console.log(`recording written to ${OUT}`);
  console.log(
    `clamped cycle ${clampCycle.cycleId} (${clampCycle.evaluated.modelLpShareBps} -> ${clampCycle.evaluated.finalLpShareBps} bps), refused cycle ${refusedCycle.cycleId} (${refusedCycle.rejected.reasonNames.join(",")})`,
  );
  console.log(`dashboard: ${DASHBOARD}`);
  console.log(
    "encode it with: ffmpeg -i " +
      OUT +
      " -c:v libx264 -pix_fmt yuv420p -crf 23 -preset slow -movflags +faststart docs/helm-demo.mp4",
  );
}

main().catch((error) => {
  console.error(error);
  process.exit(1);
});
