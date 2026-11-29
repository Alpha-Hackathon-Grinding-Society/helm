# Helm — build status

Last updated: 2026-11-29 20:05 UTC (Step 10 complete; live sync fixed and the agent restarted)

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
- Test counts after the change: 55 Foundry, 107 Python, 9 dashboard.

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
- Regression tests: `dashboard/tests/dashboard-data.test.ts` (8 tests). Against the pre-fix
  dashboard 7 of the 8 fail; with the fix all 8 pass.
- Deployed: Vercel deployment `dpl_4Dsic9v7gCRRJ1F7bh2npQLnTkZV` → production
  <https://helm-dashboard-six.vercel.app>. Verified unauthenticated: `/`, `/cycles`,
  `/policy`, `/backtest`, `/proof.json` and `/helm-demo.mp4` all 200; `/proof.json` reads the
  v2 vault and enforcer live from the chains with no errors.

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

- Python (`agent/`): **107 passed** (`pytest tests`, 2026-11-29).
- Foundry (`contracts/`): **55 passed** (`forge test`, 2026-11-29) — 20 `HelmVaultTest`,
  35 `HelmReactiveTest`.
- Dashboard (`dashboard/`): **9 passed** (`npm test`, 2026-11-29); `tsc --noEmit` clean.

## Agent

- Running: PID **81053**, supervisor PID **29794** (started 2026-11-28 03:18:05 UTC; the
  watchdog has kept it alive across restarts). Current agent started **2026-11-29
  19:35:01 UTC** after the partial-sync fix.
- **The run before this restart exposed a live bug.** The history sync stalled for ~20 h
  at `2026-11-28T22:30Z`: every attempt walked the same backlog, hit the 120 s deadline at
  the same place and threw the blocks away. The agent correctly refused to post stale
  forecasts, so 68 cycles expired unanswered. Fixed in `8565eb5`: the sync now persists
  the last block it actually read and resumes from there. The cache caught up to
  `2026-11-29T19:30Z` and is syncing normally.
- The 24-hour continuous-cycle clock therefore starts at **19:35 UTC on 2026-11-29**
  (24 h at 2026-11-30 19:35 UTC; 72 h at 2026-12-02 19:35 UTC). The previous 40.3 h
  process uptime is not claimed as 24 h of cycles, because it was not.
- Ledger: `agent/ledger/cycles-v2.jsonl` (named by `deployments/base-sepolia.json`),
  20 answered cycles. The chain has 134 cycles opened; the difference is the stale-sync
  window and is stated here rather than hidden.
- History cache: 7,968 bars, newest 2026-11-29 19:30 UTC.
- lREACT reserve: **942 calls remaining** (≈ 471 cycles ≈ 5.5 days at the 1,000-block
  cadence), no debt. Deployer Base Sepolia balance 0.01282 ETH.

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
- lREACT reserve: **14.862 lREACT**, no debt, `reserveCallsRemaining()` ≈ 1,146 calls.
  Measured burn is ~0.024 lREACT per network call and ~2 calls per cycle, so the reserve is
  ≈ 320 cycles ≈ 3.8 days at the current cadence. The contract's own estimate is optimistic
  because it assumes 0.013 lREACT per call; the measured rate is the one to plan with.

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

## Balances (2026-11-28 03:25 UTC)

- New deployer (`0x2B60BeD9D2a873813e5b334ecD8AAe10ac443De4`): 0.01283 ETH (Base Sepolia),
  0.546 lREACT (Lasna)
- New agent (`0x994E360C9bd0863Ef17Bc5Fd23e7dEa1284Da682`): 0.00999 ETH (Base Sepolia)
- Old deployer / old agent: 0.00055 / 0.00097 ETH, retired.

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
- Run #2 started 2026-11-29 20:10 UTC with the live dashboard, the repository, the
  README, the tx hashes and fresh test output; its report goes to `docs/judge-report.md`.
  A final run follows the evidence regeneration and the v2 video, before submission.

## Next action

1. Judge run #2, then fold its findings into the docs and the dashboard.
2. Regenerate `docs/EVIDENCE.md` and `agent/ledger/chain-events.jsonl` at HEAD, run
   `bash scripts/verify-deployment.sh`, and refresh the live counts in `docs/CLAIMS.md`,
   `docs/SUBMISSION.md` and the README.
3. Record the v2 demo video (clamped + refused proposal, `ProposalClamped` on chain, plain
   English), update `docs/DEMO-SCRIPT.md` and redeploy the dashboard.
4. Check DoraHacks' edit policy, then submit once the 24 h cycle clock clears (after
   2026-11-30 19:35 UTC) and the video is live.
5. Step 11 leftovers from the audit, and the Steward-derived improvements that fit:
   `JUDGES.md`, an `integration` block in `/proof.json`, and a cost-to-run table.

## Blockers

- None. The Reactive lREACT faucet on Base Sepolia (`0x2afaFD29…5967`, 1 Base ETH → 100
  lREACT) is open and was used for 9 lREACT; the A2AWire Base ETH faucet was not needed
  and not used in this session.
- Watch item (not a blocker): the enforcer's lREACT runway is ~3.8 days at the current
  cadence. If it runs low before Dec 4, either buy more lREACT with the remaining Base ETH
  or switch the cron topic to the every-10,000-block cadence, which stretches the same
  fuel by ~16× at the cost of one cycle every 2.8 hours. Both are ordinary owner calls;
  neither needs a redeploy.
