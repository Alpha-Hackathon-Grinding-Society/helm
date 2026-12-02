# Helm — build status

Last updated: **2026-12-02 04:50 UTC** (the judge's 14 defects fixed; receipt re-read added
to the live gate; final judge re-run and submission are the remaining steps).

Deadline: **2026-12-05 20:00 UTC / 21:00 WAT**. Planned submission: **2026-12-04**.
Event: Reactive Omni Buildathon, "Reactive Meets AI". Judged on Execution, Integration,
Usefulness, Craft (1–5 each, equal weight).

## Where the build stands

| | |
| --- | --- |
| Code revision | `47995aa` plus the judge-defect fixes in the working tree |
| Tests | **56 Foundry**, **118 Python**, **25 dashboard**; `tsc --noEmit` clean |
| Live gate | `bash scripts/verify-deployment.sh` → **31 checks, all passed**, exit 0 (2026-12-02) |
| On-chain record | **322 cycles**, 73 full, 69 clamped, **14 economic vetoes** (8 measured), 5 refused, 2 rebalances, 1 autonomous exit, 248 unanswered in 13 windows |
| Evidence snapshot | collected **2026-12-02 03:56 UTC**, Base blocks 64,567,757–66,309,297, Lasna 9,425,109–9,746,078; `stale: false` |
| Video | `docs/helm-demo.mp4`, **167.36 s**, 1280×720 H.264, sha256 `37cd6807…ea08`, live and hash-matched |
| Independent judge | **15/20** on `03ba9bb` (Execution 4, Integration 5, Usefulness 3, Craft 3); the 14 defects it found are fixed, re-run pending |
| Agent | systemd unit active; **process up since 2026-12-01 16:18 UTC** (11 h 42 m at 04:00 UTC; 24 h clears 16:18 UTC on 2 December) |

## Steps

| # | Step | State | Commit | Evidence |
| --- | --- | --- | --- | --- |
| 0 | Environment, audit, current live state | done | — | forge 1.9.0, pytest 9.2.0, Python 3.12, Node 24.22.2 |
| 1 | Agent + data: C6, C7, H8, H9 | done | `5ba22d2` | receipt/retry/freshness/live-state regressions |
| 2 | Vault math: C1–C4, H1–H3, H6 | done | `73392dd` | 46 Foundry tests at the time; 7 new tests fail on the parent and pass now |
| 3 | Enforcer mirror: C5, H5 (+H4) | done | `5f7ee0b` | 3 behaviour-only tests fail on the parent and pass now |
| 4 | Mock lending interest: C8 | done | `b3aa7f2` | both interest tests fail on the parent and pass now |
| 5 | Keys: C10 (new v2 deployer/agent) | done | `754815f` | key store at `~/.helm/keys`; nothing secret in the tree |
| 6 | Redeploy v2 (vault, enforcer, Lasna reactive) | done | `fd79915`, `b2e6ed4` | 21/21 chain checks at the time; 31 now |
| 7 | Restart agent + watchdog against v2 | done | `6fafcc6` | now owned by `helm-agent.service`, not a terminal |
| 8 | Honesty: C9, H10–H12, evidence at HEAD | done | `f92efeb`, `a40b45a`, `19195fc`, `3cbd702`, `feea2ce`, `fca190f`, `08a67a3`, `ce00f7b` | scenario registry; evidence regenerated at HEAD with block ranges |
| 9 | Dashboard: stale/scripted labels, one source of truth | done | `973c688` | live at <https://helm-dashboard-six.vercel.app> |
| 10 | Backtest: all four strategies, honest comparison | done | `7356817` | pinned snapshot sha256 `95a9908…`; reproduced field for field |
| 11 | Remaining Medium/Low audit items | partial | `8565eb5` | partial history-sync progress; still the cause of several unanswered windows |
| 12 | Steward-derived: judge path, integration proof, clamp fuzz, CI, outage causes, security note | done | `cf525a1`, `48b6eaf`, `022ad36`, `c6d5eb4`, `5921521`, `28f04b0` | 56 Foundry / 107 Python / 15 dashboard at the time |
| 13 | v2 demo, snapshot freshness, measured veto | done | `d51a0e0`, `86c041d` | 167.36 s video; `stale:false`; measured vetoes 307/308/317–322 |
| 14 | Refresh to 317 cycles; label the 309–316 RPC window | done | `03ba9bb` | 13 windows, 8 diagnosed; measured vetoes verified on archive state |
| 15 | Fix the judge's 14 defects: receipt re-read, dashboard labels, claims drift guard | done | `1f66931` | 73/73 receipts re-read by the gate (31 checks); 38 count phrases guarded |

### Step 13–14, in detail

- **The v2 video is recorded and live.** `docs/helm-demo.mp4` is 167.36 s, 1280×720,
  H.264, sha256 `37cd68070adc236a6d6d0d05478f4f4e79c654c2f37315f7ce206314fae9ea08`. It
  shows the live dashboard, Cycle 7 clamped 9669 → 4000 bps with `ProposalClamped` topic0
  `0xf98f1b25…fb70` and the confirmed Base Sepolia callback, Cycle 19 refused as `STALE`
  with `ProposalRejected` topic0 `0xa1f0ce68…`, and both cycles' plain-English
  explanations. The public file is the committed file, checked by sha256 after deploy.
- **The committed chain record no longer calls itself stale for ageing.** `stale` now
  means the collector's window did not reach the head **at collection time**, measured
  against the file's own `_meta.generatedAt`; how far the chain has moved since is
  published as `behindCycles` information. `scripts/liveness.py` check 3 uses the same
  rule, and both the dashboard tests and the Python liveness tests pin it.
- **The measured economic veto fired three times.** At the Lasna block before each
  verdict, `feeEdgeMeasured() == true`, 22 fee samples, volatility 412 bps (below the
  1,200 bps exit), and a fee APR far under the 300 bps lending rate:
  - cycle 307: 33 bps fee APR, `ProposalClamped(307, 9304, 0, 33)`, block 9,731,036,
    tx [`0x2c5ce411…`](https://lasna.reactscan.net/tx/0x2c5ce4114a8b8978b19ac441ee58b6fdeda9f982d7e379eee6949ad6d8504d31);
  - cycle 308: 12 bps fee APR, `ProposalClamped(308, 9302, 0, 33)`, block 9,732,040,
    tx [`0x3f8bf936…`](https://lasna.reactscan.net/tx/0x3f8bf936951a07976ce56c4ca60d1a44fe8f085c51f3ee73f51d9cc7a4c4f031);
  - cycle 317: 1 bps fee APR, `ProposalClamped(317, 3451, 0, 32)`, block 9,741,367,
    tx [`0x5083ae1b…`](https://lasna.reactscan.net/tx/0x5083ae1beafa115593c946aca7c2eb635811d8e9f312f7337efc69b2b15046a6).
  The 22 samples came from 22 labelled $10 market-maker swaps in
  `deployments/scenarios.json`. This is the measured path; cycle 1 was the unmeasured one.
- **The 309–316 window is diagnosed.** From 23:40 UTC on 1 December the Base Sepolia RPC
  repeatedly timed out its TLS handshake; the agent's history cache went two hours stale
  and the freshness gate refused to post. The cache caught up at 02:28 UTC and cycle 317
  was answered. Eight cycles expired; no funds moved.
- **The judge's All LP cost correction landed.** The report's table printed `$363`; the
  metrics file records `$0.00` because that strategy never rebalances. The row now reads
  `$0` with a dated correction note.

### Step 15, in detail

- **The gate re-reads the receipts.** `scripts/verify-receipts.py` takes the event that
  closed each full cycle — the vault's rebalance or no-trade, or the enforcer's refusal —
  fetches the receipt over JSON-RPC, and checks `status == 0x1` and the recorded block.
  `scripts/verify-deployment.sh` runs it as check 31: **73/73 receipts confirmed** on
  2026-12-02.
- **The dashboard counters now describe the chain.** "Cycles acted on" was a cycle id
  rendered under a count label; it is now "Last cycle enforced" with a `#`. The `/cycles`
  badge reads `69 proposals clamped on chain` from the chain record instead of counting
  only the agent ledger's executed clamps (`1`).
- **A refused proposal shows no clamp mask.** Cycle 19 is refused with `STALE`; the card
  fell back to the proposal's expected mask `17`. It now shows `—`.
- **`scripts/check-claims.py` guards the counts.** CI's new `claims` job compares the
  cycles, full cycles, clamps, vetoes, refusals, rebalances, exits, expiries and test
  counts quoted in README, JUDGES, STATUS, SUBMISSION, SCORING and EVENT-RULES with the
  generated registry. 35 phrases pass; a stale count fails the job.
- **The wording defects are fixed**: the video paragraph says v2, the MAE is 41.89%,
  "four moves" is 26 with the 22 swaps as their own row, the 68-cycle breakdown is
  63/4/1, the test counts are 56/118/25, the receipt and "first disagreement" claims are
  accurate, the $3,793 cost is stated as more than the 1.72-point win, and the claims
  registry no longer claims to hold every number.

## The live record

The committed evidence snapshot (`agent/ledger/chain-events.jsonl`, rendered in
`docs/EVIDENCE.md`) contains:

- **322 cycles opened** on Reactive Lasna, **73 complete** (opened → asked → proposed →
  judged → result): 68 no-trade, 4 refused by rule, 1 rebalanced. Five rejection events
  are recorded; the fifth is a second proposal on the already-spent cycle 5, so it is not
  a fifth complete cycle.
- **69 proposals clamped** by the contract; **14 stopped by the economic veto** (cycles
  1–6 unmeasured; 307, 308 and 317–322 measured); **5 refused before execution**.
- **2 rebalances moved funds**, 1 of them opened a liquidity position; **1 autonomous
  exit** acted with no proposal.
- **68 no-trades** where the permitted move was below the 1,000 bps minimum.
- **248 cycles written off unanswered** in 13 windows: 8 with a recorded cause, 5
  undiagnosed and listed as such. Outside those windows the loop answered **73 of 74**.
- Median open → proposal **56 s**; median open → enforced **53 s**; worst enforcement
  **470 s**. The worst proposal latency is cycle 160 at 5.3 hours, refused with
  `CYCLE_MISMATCH` rather than acted on.
- **26 scripted scenarios** (2 × $25,000 market-maker swaps, 22 × $10 labelled swaps, one
  stale proposal, one 18,000 bps price shock). None is organic flow or a return.

## Agent

- Supervised by `helm-agent.service` (systemd user unit, `Restart=always`), active since
  **2026-11-30 12:17:42 UTC**; the Python process is a child of `scripts/run-agent.sh`.
- **Coverage is the honest weakness.** In the last 24 h the chain opened 80 cycles and the
  agent answered 22; the rest expired while the history cache was catching up or the Base
  RPC was timing out. The process has been up through this window, but uptime is not
  coverage, and the docs say so. The process restarted on 2026-12-01 16:18 UTC after the
  host reboot; the earlier handoff read systemd's `ActiveEnterTimestamp` as the process
  start, which was wrong, and this line is the correction.
- Ledger: `agent/ledger/cycles-v2.jsonl` (named by `deployments/base-sepolia.json`),
  **73 answered cycles**. History cache: 8,193 bars, newest 2026-12-02 03:45 UTC.
- lREACT reserve: **543 budgeted calls**, no debt. Measured burn ~0.0125 lREACT per call.

## Live deployment (v2)

Base Sepolia (84532): vault `0x4211cCccaC705Cb185B19669D626Fd2f93122E98`; token
`0x741C2e0bF2C2B995e30Fe0DC9bDa95894a1922A4`; LP pool
`0x18191E5e0Ec17F02cAb661B988Ca18B87423A832`; lending pool
`0x7567278Bdd40d967991e02464409407c1E8E2caf`; callback proxy
`0x476F44b11F5C942c58f4c8E3d0300E5710743585`.

Reactive Lasna (5318007): enforcer `0xcc7F393dB71703D3E1124863fC57C9445F0De211`; cron
topic `0xe20b31294d84c3661ddc8f423abb9c70310d0cf172aa2714ead78029b325e3f4` (every
1,000 blocks ≈ 17 min).

The vault reports 126,973 USD, which is not yield: the scripted 18,000 bps shock redeemed
the LP position at the shocked price. It is labelled as a scripted artefact everywhere it
appears.

## Judge

- Run #1 (after Step 3): 14/20 — Execution 5, Integration 5, Usefulness 2, Craft 2.
- Run #2 (2026-12-01): 12/20 — Execution 3, Integration 4, Usefulness 2, Craft 3.
- Run #3 (2026-12-02, public `03ba9bb`): **15/20** — Execution 4, Integration 5,
  Usefulness 3, Craft 3. It verified six receipts, reproduced the backtest field for field
  in 4m37s, and found **14 factual or stale defects**: the v1 video paragraph, a 41.13%
  MAE, "four moves" against 26, a 68-cycle breakdown that did not add up, stale test and
  check counts, the "first disagreement" and receipt-provenance claims, three dashboard
  labels, the $3,793 comparison, and the overbroad claims provenance. The report is
  committed at `47995aa` so it remains the audit of the revision it saw.
- Every one of the 14 is fixed in Step 15. The material one: the gate now re-reads a
  decisive receipt for every full cycle (73/73, status `0x1`, block match), so
  `/proof.json`'s provenance sentence is true rather than aspirational.
- The final run is launched against the public revision after this commit is pushed.

## Next action

1. Run the three suites, redeploy the dashboard from the repo root with the 322-cycle
   evidence, and verify `/proof.json`, `/cycles` and `/helm-demo.mp4` unauthenticated.
2. Commit and push the refresh; confirm the public raw files match the local ones.
3. Run the final judge subagent; fold only factual findings.
4. Fill the organizer form: revision, builder profile URL, video, and the additional
   questions. The additional questions cannot be edited after submit, so they are filled
   completely the first time.

## Blockers

- **The DoraHacks builder profile URL is the owner's to supply.** It is the one required
  field this session cannot derive.
- **The submission itself needs the DoraHacks account.** Everything the form needs is in
  `docs/SUBMISSION.md`; entering it and pressing submit is the owner's action.
- **Coverage is a published limitation, not a blocker.** The contract's safety does not
  depend on the agent answering, and the unanswered windows are in the record with their
  causes.
