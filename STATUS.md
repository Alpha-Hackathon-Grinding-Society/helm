# Helm — build status

Last updated: **2026-12-02 00:05 UTC** (v2 video and snapshot freshness committed; measured
economic veto exercised on chain; final judge run and submission are the remaining steps).

Deadline: **2026-12-05 20:00 UTC / 21:00 WAT**. Planned submission: **2026-12-04**.
Event: Reactive Omni Buildathon, "Reactive Meets AI". Judged on Execution, Integration,
Usefulness, Craft (1–5 each, equal weight).

## Where the build stands

| | |
| --- | --- |
| Code revision | `d51a0e0` plus the measured-veto evidence and doc refresh in the working tree |
| Tests | **56 Foundry**, **118 Python**, **25 dashboard**; `tsc --noEmit` clean |
| Live gate | `bash scripts/verify-deployment.sh` → **30 checks, all passed**, exit 0 (2026-12-01) |
| On-chain record | **307 cycles**, 66 full, 62 clamped, **7 economic vetoes**, 5 refused, 2 rebalances, 1 autonomous exit, 240 unanswered in 12 windows |
| Evidence snapshot | collected **2026-12-01 23:27 UTC**, Base blocks 64,567,757–66,228,380, Lasna 9,425,109–9,731,195; `stale: false` |
| Video | `docs/helm-demo.mp4`, **167.36 s**, 1280×720 H.264, sha256 `37cd6807…ea08`, live and hash-matched |
| Independent judge | **12/20** (Execution 3, Integration 4, Usefulness 2, Craft 3), `docs/judge-report.md` |
| Agent | systemd unit active; process up since **2026-11-30 12:17:42 UTC** |

## Steps

| # | Step | State | Commit | Evidence |
| --- | --- | --- | --- | --- |
| 0 | Environment, audit, current live state | done | — | forge 1.9.0, pytest 9.2.0, Python 3.12, Node 24.22.2 |
| 1 | Agent + data: C6, C7, H8, H9 | done | `5ba22d2` | receipt/retry/freshness/live-state regressions |
| 2 | Vault math: C1–C4, H1–H3, H6 | done | `73392dd` | 46 Foundry tests at the time; 7 new tests fail on the parent and pass now |
| 3 | Enforcer mirror: C5, H5 (+H4) | done | `5f7ee0b` | 3 behaviour-only tests fail on the parent and pass now |
| 4 | Mock lending interest: C8 | done | `b3aa7f2` | both interest tests fail on the parent and pass now |
| 5 | Keys: C10 (new v2 deployer/agent) | done | `754815f` | key store at `~/.helm/keys`; nothing secret in the tree |
| 6 | Redeploy v2 (vault, enforcer, Lasna reactive) | done | `fd79915`, `b2e6ed4` | 21/21 chain checks at the time; 30 now |
| 7 | Restart agent + watchdog against v2 | done | `6fafcc6` | now owned by `helm-agent.service`, not a terminal |
| 8 | Honesty: C9, H10–H12, evidence at HEAD | done | `f92efeb`, `a40b45a`, `19195fc`, `3cbd702`, `feea2ce`, `fca190f`, `08a67a3`, `ce00f7b` | scenario registry; evidence regenerated at HEAD with block ranges |
| 9 | Dashboard: stale/scripted labels, one source of truth | done | `973c688` | live at <https://helm-dashboard-six.vercel.app> |
| 10 | Backtest: all four strategies, honest comparison | done | `7356817` | pinned snapshot sha256 `95a9908…`; reproduced field for field |
| 11 | Remaining Medium/Low audit items | partial | `8565eb5` | partial history-sync progress; still the cause of several unanswered windows |
| 12 | Steward-derived: judge path, integration proof, clamp fuzz, CI, outage causes, security note | done | `cf525a1`, `48b6eaf`, `022ad36`, `c6d5eb4`, `5921521`, `28f04b0` | 56 Foundry / 107 Python / 15 dashboard at the time |
| 13 | v2 demo, snapshot freshness, measured veto | **done** | `d51a0e0` + working tree | 167.36 s video; `stale:false` snapshot; cycle 307 measured veto |

### Step 13, in detail

- **The v2 video is recorded and live.** `docs/helm-demo.mp4` is 167.36 s, 1280×720,
  H.264, sha256 `37cd68070adc236a6d6d0d05478f4f4e79c654c2f37315f7ce206314fae9ea08`. It
  shows the live dashboard, Cycle 7 clamped 9669 → 4000 bps with `ProposalClamped` topic0
  `0xf98f1b25…fb70` and the confirmed Base Sepolia callback, Cycle 19 refused as `STALE`
  with `ProposalRejected` topic0 `0xa1f0ce68…`, and both cycles' plain-English
  explanations. The public file is the committed file, checked by sha256 after deploy.
- **The committed chain record no longer calls itself stale for ageing.** `stale` now
  means the collector's window did not reach the head **at collection time**, measured
  against the file's own `_meta.generatedAt`; how far the chain has moved since is
  published as `behindCycles` information. `scripts/liveness.py` check 3 was changed to
  the same rule, and both the dashboard tests and the Python liveness tests pin it.
- **The measured economic veto is on chain.** Cycle 307 (Lasna block 9,731,036,
  tx [`0x2c5ce411…`](https://lasna.reactscan.net/tx/0x2c5ce4114a8b8978b19ac441ee58b6fdeda9f982d7e379eee6949ad6d8504d31))
  emitted `ProposalClamped(307, 9304, 0, 33)`: `LP_ABOVE_MAX | ECONOMIC_VETO`. At block
  9,731,035 the enforcer reported `feeEdgeMeasured() == true`, 22 fee samples, fee APR
  33 bps against 300 bps lending, and volatility 412 bps — below the 1,200 bps exit. The
  22 samples came from 22 labelled $10 market-maker swaps in `deployments/scenarios.json`.
  This is the measured path; cycle 1 was the unmeasured path.
- **The judge's All LP cost correction landed.** The report's table printed `$363`; the
  metrics file records `$0.00` because that strategy never rebalances. The row now reads
  `$0` with a dated correction note.

## The live record

The committed evidence snapshot (`agent/ledger/chain-events.jsonl`, rendered in
`docs/EVIDENCE.md`) contains:

- **307 cycles opened** on Reactive Lasna, **66 complete** (opened → asked → proposed →
  judged → result), of which 61 were carried out and 5 refused by rule.
- **62 proposals clamped** by the contract; **7 stopped by the economic veto** (cycle 1
  unmeasured, cycle 307 measured); **5 refused before execution**.
- **2 rebalances moved funds**, 1 of them opened a liquidity position; **1 autonomous
  exit** acted with no proposal.
- **61 no-trades** where the permitted move was below the 1,000 bps minimum.
- **240 cycles written off unanswered** in 12 windows: 7 with a recorded cause, 5
  undiagnosed and listed as such. Outside those windows the loop answered **66 of 67**.
- Median open → proposal **56 s**; median open → enforced **53 s**; worst enforcement
  **470 s**. The worst proposal latency is cycle 160 at 5.3 hours, refused with
  `CYCLE_MISMATCH` rather than acted on.
- **26 scripted scenarios** (2 × $25,000 market-maker swaps, 22 × $10 labelled swaps, one
  stale proposal, one 18,000 bps price shock). None is organic flow or a return.

## Agent

- Supervised by `helm-agent.service` (systemd user unit, `Restart=always`), active since
  **2026-11-30 12:17:42 UTC**; the Python process is a child of `scripts/run-agent.sh`.
- **Coverage is the honest weakness.** In the last 24 h the chain opened 79 cycles and the
  agent answered 14; the rest expired while the history cache was catching up or the Base
  RPC was timing out. Cycles 305, 306 and 307 were answered consecutively, and the recent
  log shows the cache caught up. The 24 h uptime is real; it is not 24 h of answered
  cycles, and the docs say so.
- Ledger: `agent/ledger/cycles-v2.jsonl` (named by `deployments/base-sepolia.json`),
  **66 answered cycles**. History cache: 8,175 bars, newest 2026-12-01 23:15 UTC.
- lREACT reserve: **583 budgeted calls** (7.58 lREACT), no debt. Measured burn ~0.0125
  lREACT per call.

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
- Run #2 (2026-12-01): **12/20** — Execution 3, Integration 4, Usefulness 2, Craft 3 —
  `docs/judge-report.md`. Ranked weaknesses: freshness of the proof bundle, the 240
  unanswered cycles, the negative economics against all-lending, and the silent demo.
- The freshness weakness and the measured-veto gap are now addressed; the coverage and
  economics are published, not hidden. A final run follows the next redeploy.

## Next action

1. Redeploy the dashboard from the repo root with the 307-cycle evidence and verify
   `/proof.json`, `/cycles` and `/helm-demo.mp4` unauthenticated.
2. Regenerate `docs/CLAIMS.md` one last time after any further evidence pass, then commit
   and push the measured-veto evidence and the doc refresh.
3. Run the final judge subagent; fold any new findings that are factual errors.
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
