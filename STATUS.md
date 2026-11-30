# Helm — build status

Last updated: 2026-11-30 11:25 UTC (Steward items landed, docs refreshed to the live record, judge run #2 in flight)

Deadline: **2026-12-05 20:00 UTC / 21:00 WAT**. Planned submission: **2026-12-04**.
Event: Reactive Omni Buildathon, "Reactive Meets AI". Judged on Execution, Integration,
Usefulness, Craft (1–5 each, equal weight).

## Steps

| # | Step | State | Commit | Evidence |
| --- | --- | --- | --- | --- |
| 0 | Environment, audit, current live state | done | — | forge 1.9.0, pytest 9.2.0, Python 3.14.4, Node 24.22.2 |
| 1 | Agent + data: C6, C7, H8, H9 | done | `5ba22d2` | 56 Python tests; receipt/retry/freshness/live-state regressions |
| 2 | Vault math: C1–C4, H1–H3, H6 | done | `73392dd` | 46 Foundry tests; 7 new tests fail on HEAD and pass now |
| 3 | Enforcer mirror: C5, H5 (+H4) | done | `5f7ee0b` | 51 Foundry tests; 3 behavior-only tests fail on HEAD and pass now |
| 4 | Mock lending interest: C8 | done | `b3aa7f2` | 54 Foundry tests; both interest tests fail on HEAD and pass now |
| 5 | Keys: C10 (new v2 deployer/agent) | done | `754815f` | key store at `~/.helm/keys`; nothing secret in the tree |
| 6 | Redeploy v2 (vault, enforcer, Lasna reactive) | done | `fd79915`, `b2e6ed4` | 21/21 chain checks in `scripts/verify-deployment.sh` |
| 7 | Restart agent + watchdog against v2 | done | `6fafcc6` | agent PID 29805 under supervisor 29794, up since 03:18:05 UTC |
| 8 | Honesty: C9, H10–H12, evidence at HEAD | done | `f92efeb`, `a40b45a`, `19195fc`, `3cbd702`, `feea2ce`, `fca190f`, `08a67a3`, `ce00f7b` | scenario registry; evidence regenerated at HEAD with block ranges; claims link the real transactions |
| 9 | Dashboard: stale/scripted labels, one source of truth | **done** | `973c688` | live at <https://helm-dashboard-six.vercel.app>; 9 dashboard tests; unauthenticated 200 on `/`, `/cycles`, `/policy`, `/backtest`, `/proof.json` |
| 10 | Backtest: all four strategies, honest comparison | **done** | `7356817` | pinned snapshot sha256 `95a9908…`; reproduced field for field in 310 s; 55 Foundry / 107 Python / 9 dashboard |
| 11 | Remaining Medium/Low audit items | **in progress** | `8565eb5` | partial history-sync progress, so a rate-limited backlog can catch up |
| 12 | Steward-derived: judge path, integration proof, clamp fuzz, CI, outage causes, security note | **done** | `cf525a1`, `48b6eaf`, `022ad36`, `c6d5eb4`, `5921521`, `28f04b0` | 56 Foundry / 107 Python / 15 dashboard; 30 live checks pass |

### Step 12, in detail

What was taken from the Steward repository, and what was deliberately left:

- **`JUDGES.md`** — a ten-minute path for a judge: five links, one command that re-checks
  the live deployment, the five cycles worth opening, the criterion-by-criterion map of
  where each piece of evidence lives, the measured cost of running the thing, and the
  limits the entry does not hide. Taken because a judge has ten minutes, not an hour.
- **An `integration` block in `/proof.json`** — the nine subscriptions with their topic
  hashes *derived* from the event signatures, the callback authorization rules, and a
  per-cycle join (origin → proposal → evaluation or rejection → callback → confirmation).
  The join is computed, not asserted, and it is a tested pure function
  (`dashboard/src/lib/integration.ts`). It found a real defect while it was written: the
  first version demanded an evaluation, so cycle 19 — which the contract *refused* —
  counted as broken evidence. A refusal is a complete loop.
- **A clamp fuzz test** — `testFuzz_EveryProposalEndsInsideTheEnvelope`, 256 runs, checks
  the envelope holds for arbitrary proposals and that each clamp bit means what it says.
- **A CI workflow** — three jobs matching the three commands a reader runs by hand
  (`.github/workflows/ci.yml`). `forge fmt --check` is deliberately excluded: the tree is
  not formatted to the configured style and reformatting every contract is out of scope.
- **A cost-to-run table** in `JUDGES.md`, measured from receipts: 429,526 gas per
  rebalance (0.0000026 ETH), 258,096 per autonomous exit (0.0000015 ETH), 0.0125 lREACT
  per `react()` call, 0.013 budgeted in the contract so the runway is never optimistic.
- **Generated outage causes** — `deployments/outages.json`, read by the evidence
  generator, so the published cause cannot drift from the record. This retired a false
  claim: the evidence used to say the long unanswered runs happened "while the agent was
  offline", when the agent was running and correctly refusing to post on stale data.
- **`docs/SECURITY.md`** — what the contracts enforce, what they trust, and what would
  have to change before any of it touched a real balance.

Left behind on purpose: the stale demo and TODO links, the unreproducible counts, the
one-shot callbacks, and the hand-maintained evidence JSON.

- The live record the docs now carry: **179 cycles opened, 39 complete** (36 carried out,
  3 refused by rule), 36 clamped, 6 vetoed, 4 refused, 2 rebalances, 1 autonomous exit,
  139 written off in six diagnosed windows. Outside those windows the loop answered
  **39 of 40** cycles.
- Dashboard redeployed from the current tree: production
  <https://helm-dashboard-six.vercel.app>, verified unauthenticated — `/`, `/cycles`,
  `/policy`, `/backtest` and `/proof.json` all 200, and `/proof.json` now returns
  `integration.verified.allJoinsComplete: true` over 39 legs.

### Step 10, in detail

- Re-ran the backtest on the snapshot pinned in `905be61` (7,822 bars, sha256
  `95a990822282c84e2508c8d28e31daa0a6cdd579d4ae866b5c496e65f2920dfa`). `bash
  scripts/reproduce-backtest.sh` re-runs it in a temp directory and compares the fresh
  metrics with the committed file field for field: it matched, in 310 s.
- Published numbers: Helm **−4.96%** (maxDD −6.63%, 226 trades, $3,793 cost); model alone
  −4.10% (−7.15%, 111 trades); best rate now −25.66% (−25.70%, 438 trades, $18,863);
  static 50/50 −6.68% (−8.42%); all lending +0.19%; all LP −13.56% (−16.91%).
- Helm beats best rate now by **20.70 points** in 4 of 4 disjoint windows, beats all LP
  4 of 4, static 3 of 4, and loses to all lending 0 of 4 by **5.15 points**.
- The contract's economic veto **cost 0.86 points** on this window (model −4.10% → with
  veto −4.96%): it cut average LP exposure from 37.6% to 17.0% but doubled the trades
  (111 → 226) and added $2,764 of rebalancing cost. That is now the published claim in
  the README, `docs/BENCHMARK.md`, `docs/CLAIMS.md`, `docs/SUBMISSION.md` and the
  dashboard, replacing the old "veto is worth 0.64 points" sentence.
- The evaluation window (23.5 days, −25.65%) is now in `agent/models/metrics.json`; the
  dashboard reads it, so the backtest page cannot say 22.41% while the table says 25.65%.
  A drift test (`agent/tests/test_backtest_claims.py`, 6 tests) parses every published
  strategy table and the prose market move against the metrics file.
- Test counts after the change: 56 Foundry, 107 Python, 15 dashboard.

### Step 9, in detail

- The dashboard read a ledger named in the source (`agent/ledger/cycles.jsonl`) instead of the
  one the deployment record names (`cycles-v2.jsonl`), so the live run showed as an empty
  cycle log. The record now names the ledger and the dashboard, build script, claims
  generator and agent all read that one name.
- The ledger records Unix **seconds** and the page's clock is milliseconds: every timestamp
  rendered as 1970 and the freshness check reported an age of 1.8 billion seconds. Fixed in
  `dashboard/src/lib/format.ts`; the freshness maths is now in seconds.
- The dashboard now shows a **stale** state (last answer age, cycles behind the chain), the
  **scripted** state (the four operator-made moves from `deployments/scenarios.json`, matched
  by transaction hash only), and **one source of truth**: the vault's LP share is the truth,
  the enforcer's copy is labelled a cache.
- New "Two decisions the contract made" panel: one clamped proposal (cycle 7, model 96.69%
  → contract 40.00%, `ProposalClamped` Lasna `0x0ed24a…`, `Rebalanced` Base `0xca0880…`) and
  one refused proposal (cycle 5, `CYCLE_MISMATCH`, `ProposalRejected` Lasna `0xfd2343…`),
  each with the plain-English reason and the transaction that proves it.
- Regression tests: `dashboard/tests/dashboard-data.test.ts` (9 tests) and
  `dashboard/tests/integration.test.ts` (6 tests). Against the pre-fix dashboard 7 of the 9
  fail; with the fix all 9 pass.
- Deployed: Vercel deployment `dpl_4Dsic9v7gCRRJ1F7bh2npQLnTkZV` → production
  <https://helm-dashboard-six.vercel.app>. Verified unauthenticated: `/`, `/cycles`,
  `/policy`, `/backtest`, `/proof.json` and `/helm-demo.mp4` all 200; `/proof.json` reads the
  v2 vault and enforcer live from the chains with no errors.
  *(Superseded by the Step 12 redeploy, which added the integration block.)*

### Step 8, in detail

- **C9** — `deployments/scenarios.json` is the registry of every operator-made move, written
  by the scripts that make them and read by `docs/EVIDENCE.md`, `docs/CLAIMS.md` and the
  dashboard. Four scenarios recorded on v2: two 25,000 USD market-maker swaps, one
  deliberately stale proposal (refused, `CYCLE_MISMATCH`), one 18,000 bps price shock
  (→ `AutonomousExit`). The README, evidence and claims all say the 18,000 bps shock is not
  a return, and that the $26,933 it left in the vault is a scripted artefact.
- **H10/H11/H12** — claims read the compiler from the Foundry artifact, evidence scans from
  the deployment blocks and refuses a partial window, and `verify-deployment.sh` reads
  liveness from the chains.
- **Judge-checkable events now on chain (v2)**: a clamped proposal that moved funds (cycle 7,
  model 9669 → contract 4000 bps, `ProposalClamped` Lasna `0x0ed24a…`, `Rebalanced` Base
  `0xca0880…`); a refused proposal (Lasna `0xfd2343…`, `CYCLE_MISMATCH`); a model-independent
  autonomous exit (Lasna `0x4111d6…`, 9,012 bps volatility, vault pulled to zero).
- **Rate mirror** — the enforcer's lending-rate mirror was 0 because the mock pool's
  constructor emits no `RateUpdated`; announced with `setRate(300)`
  (Base `0xdbfba35c…`) and the gate now checks the mirror against the pool.

## Test counts

- Python (`agent/`): **107 passed** (`pytest tests`, 2026-11-30).
- Foundry (`contracts/`): **56 passed** (`forge test`, 2026-11-30) — 20 `HelmVaultTest`,
  36 `HelmReactiveTest` (including the 256-run clamp fuzz test).
- Dashboard (`dashboard/`): **15 passed** (`npm test`, 2026-11-30) — 9 data tests,
  6 integration-join tests; `tsc --noEmit` clean.
- Live gate: `bash scripts/verify-deployment.sh` → **30 checks, all passed** (2026-11-30).

## Agent

- Running: PID **81053**, started **2026-11-30 01:52:49 UTC** (the supervisor, PID 29794,
  has kept it alive across restarts; its own start time is 2026-11-29 19:27:42 UTC).
- Ledger: `agent/ledger/cycles-v2.jsonl` (named by `deployments/base-sepolia.json`),
  **45 answered cycles**. The chain has 179 cycles opened; the difference is the expired
  windows, each with a recorded cause.
- History cache: 8,028 bars, newest 2026-11-30 10:30 UTC.
- lREACT reserve: **838 calls remaining** (read from `reserveCallsRemaining()`), no debt.
  The measured burn is about 4.7 calls/h, so the reserve is roughly 7 days at the current
  cadence, or about 2 days if every cycle executes fully.
- **The 24-hour cycle clock starts at 01:52:49 UTC on 2026-11-30** — 24 h clears at
  **2026-12-01 01:52 UTC**, 72 h at **2026-12-02 01:52 UTC**. The 40.3 h process uptime
  before it is not claimed as 24 h of cycles, because the agent was refusing to post on
  stale data for most of it.
- **Honest note on continuity.** The host lost DNS and RPC connectivity for 3.1 hours
  (cycles 161–177), and the host was restarted once (cycles 157–159). During those windows
  the enforcer kept opening cycles and the contract wrote each one off safely. The agent
  answered 39 of the 40 cycles outside those windows. A judge reading the evidence sees
  both numbers, and both are published.

## Live deployment (v2 — current)

Base Sepolia (84532):

- Vault: `0x4211cCccaC705Cb185B19669D626Fd2f93122E98` (created block 64,567,757)
- Token: `0x741C2e0bF2C2B995e30Fe0DC9bDa95894a1922A4` (block 64,567,664)
- LP pool: `0x18191E5e0Ec17F02cAb661B988Ca18B87423A832` (block 64,567,684)
- Lending pool: `0x7567278Bdd40d967991e02464409407c1E8E2caf` (block 64,567,701)
- Callback proxy: `0x476F44b11F5C942c58f4C8E3d0300E5710743585`

Reactive Lasna (5318007):

- Enforcer: `0xcc7F393dB71703D3E1124863fC57C9445F0De211` (created block 9,425,109)
- Cron topic: `0xe20b31294d84c3661ddc8f423abb9c70310d0cf172aa2714ead78029b325e3f4`
  (every 1,000 blocks ≈ 17 min)
- lREACT reserve: **10.903 lREACT**, no debt, `reserveCallsRemaining()` ≈ 838 calls.
  Measured burn is ~0.0125 lREACT per network call and ~2 calls per cycle, so the reserve
  is ≈ 400 cycles ≈ 7 days at the current cadence. The contract's own estimate budgets
  0.013 lREACT per call, so the runway number is never optimistic.

Vault state at deployment: 100,000 USD deposited, 0 LP, 0.005 ETH callback reserve,
callback debt 0. Pool seeded with 10,000,000 USD of market-maker liquidity.

**The vault now reports 126,933.96 USD.** That is not yield: the 18,000 bps scripted shock
redeemed the LP position at the shocked price. It is labelled as a scripted artefact in the
README, the evidence and the claims, and the dashboard must carry the same label.

### v1 and the superseded v2 attempt

- **v1** (historical, labelled v1): `deployments/base-sepolia-v1.json`. Vault
  `0x9ED8FAD6627B89104b5a5C2C31334168Ce73EB77`, enforcer
  `0xf24f1d13F995a2368015868048F791426AfeD39C`. Its $126,853.75 was a scripted 18,000 bps
  mock-shock payout, not yield.
- **v2 attempt 1** (superseded): `deployments/base-sepolia-v2a.json`. Deployed 02:13 UTC,
  answered 3 cycles, then replaced because the enforcer had been deployed *before* the
  `ProposalClamped` event existed (commit `a7a7c17`), so its clamp evidence could only be
  read by decoding a bitmask. Its 5.67 lREACT reserve was recovered and moved to the live
  enforcer. Its ledger is `agent/ledger/cycles-v2a.jsonl`.
- Two stray `MockERC20` contracts exist from the failed first re-deploy and from inspecting
  Foundry's JSON output: `0xc192c4e297F31F6fF139D73F6bad66D1813d9Ad0` and
  `0xa898BA0C2fd400Ad9303870376C921321D3dcd69`. No supply, no roles, unused. They are left
  on chain rather than hidden.

## Balances (2026-11-30 09:40 UTC)

- New deployer (`0x2B60BeD9D2a873813e5b334ecD8AAe10ac443De4`): 0.01282 ETH (Base Sepolia),
  0.546 lREACT (Lasna)
- New agent (`0x994E360C9bd0863Ef17Bc5Fd23e7dEa1284Da682`): 0.00997 ETH (Base Sepolia)
- Vault callback reserve: 0.00482 ETH. Old deployer / old agent: 0.00055 / 0.00097 ETH,
  retired.

## Judge

- Run #1 (after Step 3, resumed and completed 06:52 UTC): **14/20** —
  Execution **5/5**, Integration **5/5**, Usefulness **2/5**, Craft **2/5**.
  Full report: `/home/unify/.config/opencode/project-notes/helm/judge/run1.md`.
  What the judge held it back for, and what is being done about it:
  1. *The dashboard and the submission docs still describe v1* → **the dashboard is now v2
     and live** (Step 9, `973c688`); `docs/SUBMISSION.md`, `docs/DEPLOYMENTS.md` and
     `docs/SCORING.md` are still to be regenerated from the v2 record in Step 10.
  2. *The gate exited 1 because the evidence artifact lagged the chain* → evidence is
     regenerated immediately before the gate is run, and the 10-full-cycle floor is met by
     the live run rather than by weakening the check. The chain has 14 cycles now.
  3. *The flow and the shock were operator-scripted and the $126,933 is shock-inflated* →
     labelled in the README, evidence, claims and **the dashboard**.
  4. *The backtest was not independently reproduced, and Helm loses to all-lending* →
     Step 10 re-runs it from pinned data and reports every strategy's return, drawdown and
     rebalance count, including where Helm loses.
  5. *"PyTorch" and a 10-block cadence contradict the NumPy implementation and the observed
     1,000-block cadence* → the wording is corrected in the README and the docs. The model
     is a NumPy MLP; the cron fires every 1,000 Lasna blocks.
- Run #2 (2026-11-30, in flight): the judge sees only the live dashboard, the repository,
  the README, the transaction hashes and fresh test output. Its report goes to
  `docs/judge-report.md`. A final run follows the v2 video, before submission.
- The Steward reconnaissance was folded into the entry before this run: `JUDGES.md`, the
  `/proof.json` integration block, the clamp fuzz test, CI, the generated outage causes
  and `docs/SECURITY.md` (Step 12 above).

## Next action

1. Judge run #2 lands in `docs/judge-report.md`; fold its findings into the docs and the
   dashboard.
2. Record the v2 demo video (clamped + refused proposal, `ProposalClamped` on chain, plain
   English), update `docs/DEMO-SCRIPT.md` and redeploy the dashboard.
3. **Ask the user for approval to push.** The public repo is 29+ commits behind
   `origin/main`, and the event requires the repository to be public and open-source at
   submission. Every commit is local until then.
4. Refresh the live counts, re-run the evidence generator and the gate immediately before
   submission, then submit once the 24 h cycle clock clears (2026-12-01 01:52 UTC) and
   the video is live. DoraHacks allows edits after submission, but the organizer questions
   cannot change, so they are filled completely at the first submit.
5. Step 11 leftovers from the audit.

## Blockers

- **The public repository is 29 commits behind.** `origin/main` is `c7246d8`; the local
  tree is at `28f04b0` plus the uncommitted status update. Pushing needs explicit user
  approval, and the event requires a public, open-source repository at submission.
- **The lREACT runway is a watch item, not a blocker.** 838 budgeted calls, about 7 days
  at the current cadence. If it runs low before Dec 4, either buy more lREACT with the
  remaining Base ETH or switch the cron topic to the every-10,000-block cadence, which
  stretches the same fuel by ~10× at the cost of one cycle every 2.8 hours. Both are
  ordinary owner calls; neither needs a redeploy. The Reactive lREACT faucet on Base
  Sepolia (`0x2afaFD29…5967`, 1 Base ETH → 100 lREACT) is open. The deployer's Base
  Sepolia balance is 0.0128 ETH, so the A2AWire faucet may be needed for the top-up.
