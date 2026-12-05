# Helm — build status

Last updated: **2026-12-03 16:40 UTC** (replay moved funds in and out on chain, cycles 412
and 419; `/policy` links one real transaction per rule; agent restart for the LLM back-off
fix waits for 10:04:29 UTC).

Deadline: **2026-12-05 20:00 UTC / 21:00 WAT**. Planned submission: **2026-12-04**.
Event: Reactive Omni Buildathon, "Reactive Meets AI". Judged on Execution, Integration,
Usefulness, Craft (1–5 each, equal weight).

## Where the build stands

| | |
| --- | --- |
| Code revision | `05560d3` plus this STATUS commit. The running agent (PID 461) still runs the code it loaded on 2 Dec; `18dd35d`, `1fe58fd` and `05560d3` load at the next restart |
| Tests | **56 Foundry**, **185 Python**, **70 dashboard** (offline) + 2 live suites (`npm run test:live`) at the current revision; a fresh clone of `9311f06` passed 56/122/36 on 2026-12-03 |
| Live gate | `bash scripts/verify-deployment.sh` from a **fresh clone** of `9311f06` → **31 checks, all passed**, exit 0, **73/73 receipts** (2026-12-03 06:11 UTC) |
| On-chain record | **550 cycles**, 160 full, 155 clamped, **97 economic vetoes** (90 measured), 6 refused, 4 rebalances, 1 autonomous exit, 375 unanswered in 26 windows (222 host gap, 142 agent error, 7 agent chose not to act, 4 undiagnosed); collected 2026-12-04 20:52 UTC |
| Evidence snapshot | collected **2026-12-02 03:56 UTC**, Base blocks 64,567,757–66,309,297, Lasna 9,425,109–9,746,078; `stale: false` |
| Video | `docs/helm-demo.mp4`, **128.28 s**, 1280×720 H.264, 1,793,879 bytes, sha256 `88ea643b…cc64`, live and hash-matched; the recorder's caption is corrected at `bb053c6`, but this take is not yet re-recorded |
| Independent judge | **16/20** on `81802ed` (judge #5: Execution 5, Integration 5, Usefulness 3, Craft 3); its High/Medium/Low repository defects are addressed at `bb053c6`, with only the video take itself still to refresh |
| Agent | systemd user unit active, `NRestarts=0`; **Python PID 461**, supervisor PID 420; Python up since **2026-12-02 10:04:29 UTC** (**1 h 02 m 28 s** at 11:06:58 UTC); 24 h clears **2026-12-03 10:04:29 UTC** |

## Steps

| # | Step | State | Commit | Evidence |
| --- | --- | --- | --- | --- |
| 0 | Environment, audit, current live state | done | — | forge 1.9.0, pytest 9.2.0, Python 3.12, Node 24.22.2 |
| 1 | Agent + data: C6, C7, H8, H9 | done | `5ba22d2` | receipt/retry/freshness/live-state regressions |
| 2 | Vault math: C1–C4, H1–H3, H6 | done | `73392dd` | Foundry suite green at that commit; 7 new tests fail on the parent and pass now |
| 3 | Enforcer mirror: C5, H5 (+H4) | done | `5f7ee0b` | 3 behaviour-only tests fail on the parent and pass now |
| 4 | Mock lending interest: C8 | done | `b3aa7f2` | both interest tests fail on the parent and pass now |
| 5 | Keys: C10 (new v2 deployer/agent) | done | `754815f` | key store at `~/.helm/keys`; nothing secret in the tree |
| 6 | Redeploy v2 (vault, enforcer, Lasna reactive) | done | `fd79915`, `b2e6ed4` | 21/21 chain checks at the time; 31 now |
| 7 | Restart agent + watchdog against v2 | done | `6fafcc6` | now owned by `helm-agent.service`, not a terminal |
| 8 | Honesty: C9, H10–H12, evidence at HEAD | done | `f92efeb`, `a40b45a`, `19195fc`, `3cbd702`, `feea2ce`, `fca190f`, `08a67a3`, `ce00f7b` | scenario registry; evidence regenerated at HEAD with block ranges |
| 9 | Dashboard: stale/scripted labels, one source of truth | done | `973c688` | live at the time on the first Vercel project (the dashboard moved in row 43) |
| 10 | Backtest: all four strategies, honest comparison | done | `7356817` | pinned snapshot sha256 `95a9908…`; reproduced field for field |
| 11 | Remaining Medium/Low audit items | partial | `8565eb5` | partial history-sync progress; still the cause of several unanswered windows |
| 12 | Steward-derived: judge path, integration proof, clamp fuzz, CI, outage causes, security note | done | `cf525a1`, `48b6eaf`, `022ad36`, `c6d5eb4`, `5921521`, `28f04b0` | all three suites green at those commits |
| 13 | v2 demo, snapshot freshness, measured veto | done | `d51a0e0`, `86c041d` | 167.36 s video; `stale:false`; measured vetoes 307/308/317–322 |
| 14 | Refresh to 317 cycles; label the 309–316 RPC window | done | `03ba9bb` | 13 windows, 8 diagnosed; measured vetoes verified on archive state |
| 15 | Fix the judge's 14 defects: receipt re-read, dashboard labels, claims drift guard | done | `1f66931` | 73/73 receipts re-read by the gate (31 checks); the claims guard passes |
| 16 | Refresh evidence to 322 cycles and redeploy the dashboard | done | `d0288b8` | 322/73/69/14 on `/proof.json`; live video hash matches |
| 17 | Fix judge #4's 11 defects; scope published counts to the chain snapshot; re-record the demo | done | `ac97f3c` | suites green at that commit; cycle 19 shows `—` for enforced; 128.28 s video hash-matched; the claims guard passes |
| 18 | Fix judge #5's repository defects: snapshot age, verdict transaction, count guard, recording caption | done | `bb053c6`, `230d445` | all three suites green; `tsc` clean; claims guard passes; gate 31/31 with 73/73 receipts |
| 19 | Home page "answered" ratio from one source: 73 of 322 in the committed record, not 73 over the live cycle id; redeploy the dashboard | done | `ac454c0`, `23e1758` | all three suites green; `tsc` clean; claims guard passes; gate 31/31 with 73/73 receipts |
| 20 | Final list item 1: production deploy from a clean clone of `23e1758` (the 2 Dec refusal was Vercel's free-plan daily cap) | done | — | `dpl_75tq6tGu7Yuvp1NhA79yhd3n6Nqn` Ready 2026-12-03 05:29 UTC; unauthenticated `curl` of `/` shows "73 of 322", `/proof.json` 200 |
| 21 | Final list item 2: fresh-clone path. Gate preflight exits 2 and names missing `agent/.venv`, `contracts/out` or `cast`; Node 24 in `.nvmrc`, `engines`, CI; setup table in README and JUDGES | done | `9311f06` | fresh clone: preflight printed the three missing items and exit 2; after the README steps, gate **31/31 exit 0**, 56/122/36 tests pass |
| 22 | Item 5 diagnosis and fix: a spent Kite Passport allowance was logged as `exit 6`; the agent now records `allowance spent … resets 2026-12-07T03:13:22Z`, stops calling until the reset, and passes `--no-interactive` | done (loads at restart) | `18dd35d` | 5 tests with a fake `kpass`; they fail on the parent |
| 23 | Item 3 code (startup walk-back): entries opened before the Lasna lookback no longer rewind the cursor; freshness limit cached 5 min | done (loads at restart) | `1fe58fd` | 2 of 3 new tests fail on the parent |
| 24 | Item 4 (usefulness): replay drives the mock pool with a real calm-to-busy window, per-bar real fee yield, idempotent sends, recorded as `history_replay` with linked reactions on every surface | **done**: `history_replay-1` ran 16/16 bars; **cycle 412 moved funds** (model 9118 → clamped 4000, Lasna `0x21dd9961…41fe`, Base `0xd6b3d562…2781`) | `4ca5959`, `4f3f24c` | suites green at those commits; first live attempt died on a TLS timeout before its first `setPrice` (only the token approve landed) |
| 25 | DNS fallback: agent and replay reuse the last good address when the host resolver flaps (20 DNS vs 6 TLS errors since the 10:04 start) | done (loads at restart) | `05560d3` | 3 tests; Python suite green at that commit |
| 26 | Agent restarted at 2026-12-03 07:14:00 UTC with the owner's approval (the 24 h mark was already broken), loading `18dd35d`, `1fe58fd`, `05560d3` | done | `a5113af` | log: `cycles [207]: verdict older than the Lasna lookback; left unreconciled` immediately, no backlog walk. Cycles 413–416 then expired because the **host suspended for about 84 min** (wall clock +11,565 s, kernel uptime +6,529 s, around 07:16–08:40 UTC), not because of the restart; cycle 417 was answered at 08:32 |
| 27 | lREACT: enforcer funded with the deployer's 0.5 lREACT (`0x59b7994843b7e9db06efd3b44902abdacbe23ee2f2d764b323c4c791e364549c`), reserve 294 → 330 calls; JUDGES links and cron-downshift wording fixed | done | `439bcb9` | more runway needs Base Sepolia ETH from the owner |
| 28 | Base Sepolia ETH from the owner bought 15 lREACT (`0xffc4474d…4b54c`); enforcer funded 14.9 (`0xc367d147…578e`), reserve **1,456 calls**, debt 0. Kite allowance raised by the owner to $0.60/week; a new allowance-bound session created | done | `11228da` | `11228da` caps the spent-allowance back-off at 30 min so a top-up is seen; loads at the next restart |
| 29 | Replay full loop: cycle 412 into LP (clamped 9118 → 4000), 417–418 held, **cycle 419 vetoed and moved the vault back to 0%** (Lasna `0x598c28d6…57cd`, Base `0x3e7b6657…fc3d`); all linked in `history_replay-1` | done | `56b94d2` | |
| 30 | `/try` decision: the deployed contracts expose **no view that runs the clamp** (`_onProposal` is internal, `react()` is `onlySystem`, Lasna RPC rejects `eth_simulateV1`). The frontend port written before that decision is **stashed, not committed** (`stash@{0}`), kept only as a cross-check | done | — | option 1 (run the deployed bytecode in an in-process EVM) is next, 4 h limit |
| 31 | `/policy` "where each rule fired": one real transaction per rule — clamp (cycle 7), measured veto (307), STALE refusal (19), forced exit (8, labelled shock) — from `dashboard/src/lib/rules-fired.json`; the live gate's receipts check now re-reads all 6 (status, block, event topic from the right contract) | done | this commit | verified live 2026-12-03 09:3x UTC: 6/6 |
| 32 | **Agent restart (item 3)**: the host rebooted at **09:20:13 UTC** (boot log; likely battery) and systemd restarted the agent at 09:21:07 on HEAD, which already held `18dd35d`, `1fe58fd`, `05560d3`, `11228da`. No second restart. Walk-back fix seen at start (`cycles [207] … left unreconciled`); cycles 419, 420, 421 all answered; **cycle 420 got an LLM explanation** (7.2 s); 421 fell back on a 10 s network timeout | done | — | the 24 h interval was already broken by the 3 Dec suspend; the replay that moves funds ran before this (cycles 412–419, item 29) |
| 33 | **/try (option 1)**: `/try` and `/api/try` run the **deployed enforcer bytecode, fetched from Lasna**, in an in-process EVM (`@ethereumjs/evm` 10.1.3): limits written into slots 9–16, a cycle opened, `react()` called as the service provider `0x8888…8888`; the answer is the contract's own events. No copy of the rule in the dashboard | code done | this commit | **bytecode reproduces all 69 recorded verdicts** from historical state (`npm run test:live`, 89 s); **cross-check vs the stashed copy: 207/207 agree** over 3 envelopes × 69 cycles, 0 indeterminate (scratch run, stash not committed); live route tests: clamp, forced exit, STALE refusal, bad input → 400. Local latency: cold 4.6–5.2 s from this host, warm 0.13–0.45 s. **p95 on Vercel still to measure** after deploy |
| 34 | Evidence refresh at 10:07 UTC on 3 December (422 cycles then); six new expiry windows diagnosed from the log into `outages.json` (stale history ×2, restart walk-back, host suspend ×2, DNS); `docs/VETOES.md` generated from the chain (**104 of 58 vetoes on a measured edge**) and guarded by `check-claims.py`; collector's veto example no longer calls cycle 1 "measured"; JUDGES path fixed the same way and gains the replay loop and `/try`; README/SUBMISSION/SCORING counts regenerated; ledger snapshot to cycle 422 committed through the index (live file untouched) | done | this commit | guard 53/53 |
| 35 | Redeploy + live check: `92951a4` deployed to production from a clean clone (`helm-dashboard-h9hrqo9l3`); unauthenticated `curl` 200 on `/`, `/cycles`, `/policy`, `/backtest`, `/try`, `/try?lpMax=2000&ask=9000` (label and `ProposalClamped` present) and `/proof.json`; gate **31/31** (121/121 receipts, 6/6 rule links). `/api/try` on Vercel, 40 varied requests, 40 ok: **function time p50 13 ms, p95 825 ms, max 1.2 s** (`elapsedMs`, includes Lasna reads); **end-to-end from this host p50 0.64 s, p95 4.94 s, max 6.1 s** (cold starts plus WSL network). Under 5 s at p95, with little margin end to end | done | `92951a4` | `measure-try.mjs` |
| 36 | Guard gap: the widened `check-claims.py` found drift the old patterns missed (window counts written as words, "answered N of M", "N complete cycles out of M", the measured-veto count in words, and short-form test counts in table rows); fixed in JUDGES, SCORING, SUBMISSION, EVENT-RULES, plus stale latencies (53/50/516 s) and the test total. `agent/tests/test_check_claims.py` fails on the old guard and passes on the new | done | this commit | guard 83/83 |
| 37 | /try latency follow-up (30 min cap, took ~17): **the slow tail is cold starts.** The first measurement's slowest request (6.1 s) spent ≥4.9 s outside the handler (handler max 1.2 s); `/api/try` now reports `instance.fresh`, and on `7783821` the two slowest of 40 requests were exactly the two fresh instances. Fixes: bytecode cached per address for the instance's life; 8 s hard deadline → plain message + real cycle (19 if late, else 7), API 504; running state "Running Helm's deployed enforcer… usually 2–4 s" on submit and streamed via `loading.tsx` for direct links. Re-measured on production (`helm-dashboard-cbncez2yh`), 40/40 ok: **cold start 3.8 s end to end (1.1 s in the handler); p50 0.36 s, p95 1.77 s, max 3.8 s** (was p95 4.94 s, max 6.1 s). Live pages 200 unauthenticated | done | `7783821` | `try-deadline.test.ts` (6) |
| 38 | Claims checker gap (30 min cap): the keyword skip ("v1", "historical", "at the time", …) is gone. A line is history only with the explicit v1 marker (the token v1 in parentheses), and every number on it must be a value in `deployments/v1-frozen.json`, derived once from `agent/ledger/chain-events-v1.jsonl` by `scripts/freeze-v1.py` (Lasna blocks 8,521,751–9,205,001, Base 59,724,279–63,373,669; `--check` re-derives it). It found 16 mismatches: period test counts in this log (rows 2, 12, 17–19, 24, 25; replaced by "suites green at that commit"), v1 numbers on unmarked lines (SCORING, SUBMISSION, README table), the v1 start date (record: **16** Nov 22:05 UTC, docs said 17), the 18,000 bps shock cited for v1 (that shock is v2's; removed from the v1 line) and the "10-block" cadence (not in the record). 3 new regression tests, 2 of which fail on the previous guard. Guard 127/127 | done | this commit | `test_check_claims.py` (9) |
| 39 | Unslop audit, polish mode (approved): light slop, plus one real defect. The home "Right now" panel broke values one character per line (`$126,833` over four lines, "running" down the page), because `.kv` sized its label column `auto`; it is now bounded and both lists share one edge. Labels are sentence case at normal tracking (uppercase tracked mono removed from eyebrows, stat labels, table heads, key-value labels, badges); muted ink lifted to 5.3:1. Hero: one primary action, "Try your own limits", plus "Cycle log"; the other two links moved into the text. One count format (`1,112 ms`, `1,200 bps`). `/try` answer opens with the split bar (model ask, the visitor's ceiling, the band the contract removed). Palette, type, layout and section order unchanged | done | this commit | `polish.test.ts` (3; 2 fail on the old CSS) |
| 40 | Redeploy `6b54bfc` (polish): **blocked by Vercel's free deploy quota**, `api-deployments-free-per-day` ("more than 100", refused 2026-12-03 15:12:27 UTC). The error carries no reset time, and a probe shows the quota is checked only when a deployment is actually created, so nothing reads it without spending a deploy. The team's listed deployments never pass 100 in any 24 h window (94 before the first refusal, 79 at it); 68 of them are Git builds of another, paused project on the team (state BLOCKED), so the counter includes entries the API does not list. Latest reset per the message: **2026-12-04 15:12 UTC**. Helm itself cannot deploy on push (no Git link, `createDeployments: disabled`, CI does not deploy). Retry loop stopped; every remaining dashboard change ships in **one** production deploy from a clean clone of HEAD. The live site still serves `7783821` (healthy, gate 31/31) | blocked (quota) | `6b54bfc` pushed | `vercel api /v6/deployments`, probe |
| 41 | UI redesign (owner asked for a full redesign, then gave their own Vigil site as the reference): warm ink and paper palette, Hanken Grotesk with Geist Mono figures, top nav with one primary action and live chain status, overview rebuilt as hero plus **verdict gauge** (model's ask, owner's envelope, enforced value, cut hatched in amber, played once on /try and the hero, off under reduced motion), a process strip, a paper "how it works" band built from the six legs and their event names, and an ink "right now" band; inner pages restyled, chart series recoloured. Content, data sources and section contents unchanged; "Right now" moved below the hero by the approved layout | done locally, **not deployed** (quota) | this commit | dashboard 56/56 (4 new: contrast of every text token on every surface, 44 px buttons, reduced motion), tsc, `next build`, screenshots at 1440 and 390 px; guard green |
| 42 | Mirror to the owner's GitHub for the new Vercel account: `unifyWeb3/helm` existed (private, MIT, 82 commits behind, nothing of its own, no tags on either side), so `main` was pushed as a fast-forward and the repo made **public** (confirmed while logged out: public, MIT, `main` = org `main`). History scanned first: none of the 5 real keys in `~/.helm/keys` appears in any of 618 blobs; 29 secret-shaped strings are empty templates, code reading keys from the environment, and public token addresses. `origin` now pushes to both repos; the org repo stays the source of truth | done | `4fa978c` on both | `git merge-base --is-ancestor`, blob scan, GitHub API |
| 43 | Live dashboard moved to **https://helmtheta.vercel.app** (owner's new Vercel account, imported from `unifyWeb3/helm`). Checked logged out: `/`, `/cycles`, `/policy`, `/backtest`, `/try`, `/api/state`, `/proof.json`, `/helm-demo.mp4` all 200, serving the redesign, live cycle read from Lasna. `/try`, 40 requests: 40 ok, cold start **3.6 s** (server 1.7 s), p95 **2.4 s**, max **3.6 s**, median 0.3 s. The URL is now written once (`dashboardUrl` in `deployments/base-sepolia.json`) and the guard fails on any other `*.vercel.app` host in the checked docs (regression test added; Python 158 → 159) | done | this commit | `measure-try.mjs`, guard, pytest |
| 44 | Forecast grading re-computed on the forecast's own scale. The enforcer's on-chain running error compares an annualised forecast for the real Base mainnet pool with a per-step measure on the scripted Base Sepolia pool (two scales, two markets), so it is not a skill measure; the contract stays frozen. `scripts/grade-forecasts.py` reads the `ForecastGraded` events from Lasna (141), the posted forecasts from the ledger and the real pool's bars, and re-grades 139 cycles beside last-value and EWMA baselines: volatility MAE 5993.0 vs 7538.5 / 7546.3 bps, fee yield 2112.3 vs 2645.7 / 2957.6; the model's mean error is lower on this sample (tested in row 47: not statistically significant). Inputs committed as a snapshot; the guard checks the numbers and the language-model explanation split (14 of 121 in the evidence snapshot) | done | this commit | pytest (3 new + 1 guard), guard |
| 45 | README restructured on the owner's reference pattern (enoch208's Clasp and Crux): centred header with a real screenshot of the live dashboard, badges (the test badge is guard-checked), the tagline and the demo first, a table of contents, "The problem", "What Helm is", "Verify it yourself in 30 seconds" (three no-clone commands with outputs captured from the live deployment on 3 Dec, plus three with a clone), "What's real vs simplified", "Tech stack" and "License". All body sections kept; every in-page anchor resolves | done | this commit | guard, badge regression test, anchor check |
| 46 | Dashboard: every cycle card has a link (`/cycles#cycle-7`) that scrolls it clear of the sticky bar and replays its own recorded cut after hydration (a CSS `:target` rule finished while the long page was still parsing, measured in a browser, so a client component starts it instead). The overview card now says "latest cycle in the committed record", so it no longer reads as the live cycle beside the top bar's live number | done | this commit | dashboard tests at 62 then, `next build`, browser sample of the animation |
| 47 | Forecast skill tested. `scripts/forecast-significance.py`: per-cycle loss differences against last value and EWMA on the 139 re-graded cycles, 10,000-resample bootstrap (seed 20261204), a block bootstrap (4-cycle blocks, because forecasts 15 minutes apart with a one-hour horizon overlap) and Diebold-Mariano with a lag-3 Newey-West variance and the HLN correction. Every block interval crosses zero and DM p runs 0.09–0.32, so README, SUBMISSION, JUDGES and the dashboard say "comparable to simple baselines on 139 live forecasts; the difference is not statistically significant"; the claims guard checks that sentence and rejects "beats" for forecasts | done | this commit | pytest, dashboard tests at 62 then, guard |
| 48 | Agent health on the dashboard. The top bar's new **Agent** item reads the vault's last `ProposalPosted` from Base Sepolia (`dashboard/src/lib/agent-health.ts`, `readAgentHealth` in `lib/chain.ts`) and says "down" when none landed in 45 minutes, two consecutive missed cycles; `/api/state` carries the same `agent` field. Checked against the live chain: answering, last cycle 533, 1 min. Added after the host was suspended or off for most of 11:21–19:02 UTC on 4 December and the agent missed cycles 506–530 without the site saying so | done | this commit | dashboard tests at 65 then |
| 49 | Agent outages diagnosed and fixed at the cause, 4 December. Evidence (Windows event log, VM journal, OOM dumps): cycles 450–501, 506–516 and 529–530 were the laptop sleeping on lid close (Kernel-Power 42, 'Button or Lid'); 518–521 and 523–527 were the VM running out of memory under two ffmpeg renders of the demo film (~1 GB each, swap exhausted, no clock jump, ended by the OOM killer at 16:22:32 and 17:03:35 UTC); WSL then stopped the idle VM at 17:20:49 (no `.wslconfig`); 503 was an RPC broken pipe. The agent resumed on its own after every gap with no restart (pid 368 answered 502, 517 and 522; pid 438 answered 531). Fixes: lid on AC = do nothing (19:51 UTC); `.wslconfig` `vmIdleTimeout=-1` and `swap=8GB`; agent `OOMScoreAdjust=-800`; renders only under the render rule below. Monitoring: `scripts/agent-health.py` on a 5-minute systemd timer (`agent/logs/health.json`, `health.log` 'ALERT agent not answering'); agent labels host gaps in `agent/ledger/host-gaps.jsonl` (`cd0c69f`); dashboard banner with the last answered cycle and the 24 h share (`8bd3d03`); `scripts/uptime.py` (`2e7de62`). Every missed window is classified in `deployments/outages.json`: host gap 130 cycles, agent error 142, agent declined 7, undiagnosed 96. Restart: `wsl --shutdown` after cycle 535; VM booted 20:18:16 UTC with 8 GB swap. First closed-terminal test **failed**: the VM stayed up (`uptime -s` unchanged) but WSL powered the distro off at 20:19:53 UTC and nothing ran until a terminal reopened at 20:35:03; the agent's new gap detector logged it (`host gap (down) 20:19:49Z → 20:35:19Z (930 s)`), and no cycle was lost (536 was answered after the restart). Fallback applied at 20:37:13 UTC: Windows logon task `HelmWslKeepAlive` (`conhost --headless wsl.exe -d Ubuntu --exec sleep infinity`, restart on failure). Re-test **passed** (terminals closed about 20:39–20:44 UTC: no power-off in the journal, agent pid 302 and its 20:35:06 service start unchanged, kernel boot 20:18:16 unchanged). **The host fix took effect at 20:37:13 UTC on 4 December; the first cycle opened after it, cycle 537, is the fix cycle** (`deployments/uptime-fix.json`). From cycle 537 the answered share is reported beside the whole-run share, never alone (`docs/UPTIME.md`, guard rule `b07bc43`). Undiagnosed misses re-checked against the Windows log: 92 of 96 were lid sleeps on 30 Nov–1 Dec (`fa6112e`); 300–302 and 304 stay undiagnosed. | done; post-fix cycles accumulating |

## After a Windows restart (owner, 4 December)

Windows updates are paused and `NoAutoRebootWithLoggedOnUsers` is set; the owner stays logged in with the screen locked. There is deliberately no boot-without-login task, so **a Windows restart pauses the agent until someone logs in.** After the login no manual step is needed: the logon task `HelmWslKeepAlive` starts the Ubuntu distro, systemd starts `helm-agent.service` (enabled, `Linger=yes`, `WantedBy=default.target`; it came up by itself 4–11 s after systemd on all three starts on 4 December, 18:01, 20:18 and 20:35 UTC), and the agent writes the pause to `agent/ledger/host-gaps.jsonl` as a `down` gap; `scripts/uptime.py` closes it with the first cycle answered after it (the 20:19–20:35 gap closes with cycle 536). The logon task's cold start after a real restart is verified by its wiring (trigger `MSFT_TaskLogonTrigger user=UNIFY\unify`), not yet observed.

Check from PowerShell after a login: `wsl -d Ubuntu -- bash -lc "systemctl --user is-active helm-agent"` (prints `active`; tested 20:51 UTC). If it ever prints anything else: `wsl -d Ubuntu -- bash -lc "systemctl --user start helm-agent"`.

## Snapshots and the final refresh (owner, 4 December)

Exactly two committed ledger snapshots are allowed: tonight's checkpoint (after cycle 539) and a
final one at about 08:00 UTC on 5 December. Each is taken by hand with
`bash scripts/refresh-evidence.sh` (copy and scan, collector, veto split, uptime, registry, fill
the pair and the snapshot label, guard, three suites, gate, summary). It never commits and
restores everything on a failed step. The live ledger is never moved, locked, renamed or
staged; nothing runs the refresh on a schedule.

**Checkpoint done** (snapshot 1 of 2): ledger copied at 00:46:35 UTC on 5 December, cycles 1 to 550, committed in `ab1aa23` and pushed to both remotes (GitHub API: both heads `ab1aa23`). The refresh passed all ten steps (scan 0 findings, guard 205 phrases, suites 56/185/70, gate 31/31). The live site redeployed from the push; fetched logged out at 01:04 UTC it names the same snapshot, its committed-record line reads 174 of 550 answered and 169 clamped (equal to `docs/CLAIMS.md`), and `/api/health` answers 200. Two earlier attempts stopped on the guard and on a stale dashboard test, restored every file, and committed nothing (fixed in `53e4267`, `62e38a0`, `2a26715`).

Tomorrow, in order: run the refresh at about 08:00 UTC; review and commit the snapshot with
its cycle range and UTC time in the message; push to both remotes; redeploy the dashboard;
verify the live site logged out; final judge run on the live site and the repository. The
DoraHacks answers are written from that refresh's summary only.

### The film: capture after the final state is live (owner, 4 December)

The voice-over carries no number that changes with the run (V11 rewritten). The picture may
show run numbers only from the final captured state; nothing is blurred or cropped. The three
dashboard shots with live counts (`overview`, `cycles`, `graded` in
`~/helm-film/capture/capture.mjs`) are recaptured tomorrow, in this order and only in this order:

1. **Refresh.** `bash scripts/refresh-evidence.sh` at about 08:00 UTC; read its summary.
2. **Push.** Review the diff, commit the snapshot (cycle range and UTC time in the message),
   run the guard, push to both remotes.
3. **Deploy.** Redeploy the dashboard from that commit.
4. **Verify.** Logged out (a private window, or `curl` with no cookies): the overview's
   committed-record line names the same snapshot label as the README, and its counts equal
   `docs/CLAIMS.md`; the deployment is not behind Vercel protection.
5. **Capture.** From the deployed site, logged out, mechanism close-ups rather than the full
   dashboard: the verdict gauge with the clamp (cycle 7's card, its replayed cut and the
   `LP_ABOVE_MAX` label); a missed cycle with its cause label on `/cycles` (a lid-sleep cycle,
   "host gap (agent suspended)"); a graded forecast with its on-chain transaction (the dashboard shows only the
   graded count, so this shot is the `ForecastGraded` log of a named cycle on Reactscan, the same
   way V06 shows cycle 7's `ProposalClamped`; `forecastGraded.txHash` in the chain record names it); and the
   overview's committed-record line with the snapshot label, so every number on screen is the
   committed README's and snapshot's.
6. **Render.** Only under the render rule below (`systemd-run --user --scope -p MemoryMax=2G
   -p MemorySwapMax=0 nice -n 19`, `-threads 2`, one at a time), never in the first hour
   after a VM restart.
7. **Upload.** Replace `docs/helm-demo.mp4`, update its hash where the docs cite it, guard,
   commit, push to both remotes, and re-verify the live video URL logged out.

## Render rule (owner, 4 December)

Every ffmpeg or film render runs as `systemd-run --user --scope -p MemoryMax=2G -p MemorySwapMax=0 nice -n 19 <command>`, with ffmpeg `-threads 2`, one render at a time. No renders in the first hour after a VM restart. If a render can run on the Windows side instead, prefer that. Why: two uncapped renders ran the VM out of memory on 4 December and cost cycles 518–527.

### Step 13–14, in detail

- **The first v2 video was recorded and made live at Step 13.** It was 167.36 s,
  1280×720, H.264, sha256 `37cd68070adc236a6d6d0d05478f4f4e79c654c2f37315f7ce206314fae9ea08`.
  It showed the live dashboard, Cycle 7 clamped 9669 → 4000 bps with `ProposalClamped`
  topic0 `0xf98f1b25…fb70` and the confirmed Base Sepolia callback, and Cycle 19 refused
  as `STALE` with `ProposalRejected` topic0 `0xa1f0ce68…`. It was replaced in Step 17
  because it also rendered Cycle 19's expected values as an enforced clamp; the current
  file is the 128.28 s recording described above, and its served hash matches the
  committed file.
- **The committed chain record no longer calls itself stale for ageing.** `stale` now
  means the collector's window did not reach the head **at collection time**, measured
  against the file's own `_meta.generatedAt`; how far the chain has moved since is
  published as `behindCycles` information. `scripts/liveness.py` check 3 uses the same
  rule, and both the dashboard tests and the Python liveness tests pin it.
- **At the time of this entry, the measured economic veto had fired three times.** At the Lasna block before each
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
  badge reads the clamp count from the chain record instead of counting only the agent
  ledger's executed clamps.
- **A refused proposal shows no clamp mask.** Cycle 19 is refused with `STALE`; the card
  fell back to the proposal's expected mask `17`. It now shows `—`.
- **`scripts/check-claims.py` guards the counts.** CI's new `claims` job compares the
  cycles, full cycles, clamps, vetoes, refusals, rebalances, exits, expiries and test
  counts quoted in README, JUDGES, STATUS, SUBMISSION, SCORING and EVENT-RULES with the
  generated registry. The claims guard passes; a stale count fails the job.
- **The wording defects are fixed**: the video paragraph says v2, the MAE is 41.89%,
  "four moves" is 26 with the 22 swaps as their own row, the 68-cycle breakdown is
  63/4/1, the test counts are 56/117/33, the receipt and "first disagreement" claims are
  accurate, the $3,793 cost is stated as more than the 1.72-point win, and the claims
  registry no longer claims to hold every number.

### Step 16–17, in detail

- **Judge #4 scored the public `2996572` 15/20 and found 11 defects.** Ten were factual or
  labelling defects in the proof surface — a refused proposal rendered as a clamp, two
  different clamp counts, "last cycle enforced" naming a cycle id, an undated video card,
  a claims registry naming the wrong revision, three README misstatements, a 55 s median
  printed as 56 s, and `/proof.json` mixing ledger and chain counts without a scope — plus
  the submission document's blank required fields. The report is committed as
  `docs/judge-report.md`; its judged revision is stated at the top so it remains the audit
  of what it saw.
- **One rule now decides what may be called "enforced".** `dashboard/src/lib/verdict.ts`
  is shared by the home page, the cycle page and the tests. The chain record is the
  authority; the agent's ledger is only a fallback. A refused proposal has no enforced
  number, no range and no clamp mask, and a duplicate refusal on an already-spent cycle is
  shown as an extra refusal rather than as that cycle's verdict. Cycle 19 now reads
  `REJECTED`, `refused: STALE`, enforced `—`, clamp mask `—`.
- **The clamp count comes from the chain.** The home page reads the clamp count and the
  last judged proposal from the chain record, and the recent-cycles table uses the same verdict
  rule. The `/cycles` page and home page therefore agree with each other and with
  `/proof.json`.
- **Published counts are scoped to the committed snapshot.** The live agent ledger keeps
  growing after a collection, so the dashboard's build step and `scripts/claims.py` now
  keep only cycles the committed chain record covers. The published dashboard shows 73
  answered and 69 clamped, matching the chain record, rather than 79/74 against 73/69.
  Newer answers appear at the next collection, and the home page labels the snapshot as
  behind the live chain.
- **The claims registry names bytes, not a commit.** A generated file cannot contain the
  hash of the commit that will contain it, so `docs/CLAIMS.md` now records the SHA-256 of
  the chain record, metrics file and deployment record the rows were read from.
  `scripts/check-claims.py` guards the count phrases in the prose; the claims guard passes.
- **The dashboard has regression tests for the verdict rule.** Seven new tests in
  `dashboard/tests/verdict.test.ts` pin the real cycle 19 refusal, cycle 207 clamp, cycle
  5 duplicate refusal, the no-verdict case, chain-over-ledger precedence and the ledger
  fallback; one more test pins the snapshot-scoped cycle list. The suite is **33 passed**.
- **The video was re-recorded, because the old one showed the defect.** The old video
  rendered cycle 19 as a clamp with an enforced 0.00% and a mask the chain never emitted.
  The new recording is **128.28 s**, 1,793,879 bytes, sha256
  `88ea643b4750e043496d0a4847814c2f4843788da58e1229ad48d448fd7ccc64`. Frames were checked
  for cycle 19 (single refusal explanation, enforced `—`), cycle 7 (96.69% → 40.00%,
  `ProposalClamped` topic0) and the closing card (322/73/69/5/1, dated
  `2026-12-02 03:56:27 UTC`). The served file's hash matches the committed file.
- **The gate was re-run after the final deploy: 31/31 checks, 73/73 receipts** re-read
  from the chains with status `0x1` at the recorded block.

## 3 December findings

- **The 24 h unbroken-run mark did not happen.** The process (PID 461) was never restarted,
  but the host was suspended: the kernel's monotonic uptime is 6.1 h against 20 h of wall
  time, and the ledger has no answers between cycle **352** (proposed 2026-12-02 12:56:46
  UTC) and cycle **397** (opened 2026-12-03 02:30:46 UTC). Cycles 353–396 expired
  unanswered. Do not claim a 24 h unbroken run; report cycles answered.
- **Why the LLM explanations stopped (item 5).** Not a code defect: the Kite Passport
  account allowance is **$0.10 per week**, each explanation costs **$0.007307**, and the
  week starting 2026-11-30 03:13 UTC was spent by cycle 195. `kpass` then refuses with exit
  6, which the agent recorded only as `exit 6`. The allowance resets **2026-12-07 03:13
  UTC**, after the deadline. One diagnostic call on 3 Dec cost $0.002 (Base tx
  `0xcecbee20f173f97ce120b94cfd82755294a250b7c8cc932aaaf3dbe32220ca03`).
- **Disk:** `/tmp` is a 1.9 GB tmpfs, so fresh clones go under `~/.cache/helm-fresh`.

## The live record

The committed evidence snapshot (`agent/ledger/chain-events.jsonl`, rendered in
`docs/EVIDENCE.md`) contains:

- **550 cycles opened** on Reactive Lasna (collected 2026-12-04 20:52 UTC), **174 complete**
  (opened → asked → proposed → judged → result): 152 no-trade, 5 refused by rule, 3
  rebalanced. Six rejection events are recorded; one is a second proposal on the
  already-spent cycle 5, so it is not a complete cycle.
- **169 proposals clamped** by the contract; **97 stopped by the economic veto** (90 on a
  measured edge, 7 before the contract had measured one: cycles 1–6 and 411;
  `docs/VETOES.md`); **6 refused before execution**.
- **4 rebalances moved funds** (cycles 7 and 412 into liquidity, 8 and 419 back out); **1
  autonomous exit** acted with no proposal.
- **375 cycles written off unanswered** in 26 windows, each labelled by cause in
  `deployments/outages.json`: 222 host gap (agent suspended), 142 agent error, 7 agent chose
  not to act, 4 undiagnosed (`docs/UPTIME.md`).
- Median open → proposal **51 s**; median open → enforced **50 s**; worst enforcement
  **516 s**. The worst proposal latency is cycle 160 at 5.3 hours, refused with
  `CYCLE_MISMATCH` rather than acted on.
- **27 scripted scenarios** (2 × $25,000 market-maker swaps, 22 × $10 labelled swaps, one
  stale proposal, one 18,000 bps price shock, one 16-bar history replay). None is organic
  flow or a return.

The published dashboard and `docs/CLAIMS.md` read this snapshot; the live ledger moves past
it between collections, and the home page shows the snapshot as behind the live chain rather
than silently counting newer rows.

## Agent

- Supervised by `helm-agent.service` (systemd user unit, `Restart=always`). The host
  rebooted at **2026-12-03 09:20:13 UTC** and systemd restarted the agent at **09:21:07
  UTC** on the code that includes `18dd35d`, `1fe58fd`, `05560d3` and `11228da`. The 24 h
  unbroken-run mark was not reached (host suspends on 2–3 December); report cycles answered,
  not uptime.
- **Coverage is the honest weakness.** In the snapshot's last 24 h the chain opened 80
  cycles and the agent answered 22; the rest expired while the history cache was catching
  up or the Base RPC was timing out. Uptime is not coverage, and the docs say so.
  (Superseded 4 December: answered shares are reported from the chain in `docs/UPTIME.md`.)
- Ledger: `agent/ledger/cycles-v2.jsonl` (named by `deployments/base-sepolia.json`). The
  committed file holds the **73 answered cycles** the chain snapshot covers; at 11:03 UTC
  the live file had **93 rows**, last cycle **345**, answered at **10:50:22 UTC**. History
  cache: 8,222 bars, last synced **11:05:53 UTC**.
- lREACT reserve: **about 472 calls remaining** at the 10:48 UTC gate, reserve healthy, no
  network debt. Measured burn ~0.0125 lREACT per call.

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
- Run #4 (2026-12-02, public `2996572`): **15/20** — Execution 4, Integration 5,
  Usefulness 3, Craft 3. It confirmed the 31-check gate and 73/73 receipts, reproduced the
  backtest field for field, and found **11 defects**: a refused proposal rendered as a
  clamp, two different clamp counts, "last cycle enforced" naming a cycle id, an undated
  video card, a claims registry naming the wrong revision, three README misstatements, a
  55 s median printed as 56 s, `/proof.json` mixing ledger and chain counts without a
  scope, and the submission document's blank required fields. The report is committed as
  `docs/judge-report.md`, with its judged revision at the top.
- All ten factual/labelling defects are fixed in Step 17; the eleventh is the owner's two
  blank fields and is listed under Blockers.
- Run #5 (2026-12-02, public `81802ed`): **16/20** — Execution 5, Integration 5,
  Usefulness 3, Craft 3. It re-ran all three suites, the gate, receipt and bytecode
  checks, and the backtest, and found **1 High, 1 Medium and 3 Low** repository defects:
  stale judge-facing test counts, snapshot age attributed to the live agent, cycle 207's
  missing verdict link, STATUS's stale guard count, and the recording caption naming the
  wrong interval. It separately listed the two owner-supplied submission blanks. The full
  report is `docs/judge-report.md` at `bb053c6`.
- The repository fixes are at `bb053c6`; the clean-checkout command correction is at
  `230d445`. The corrected dashboard has not been redeployed and the video has not been
  re-recorded in this scoped pass, so the public video still contains the old caption.

## Next action (3 Dec, deploy quota)

1. UI redesign (app shell, sidebar, verdict gauge; direction approved 3 Dec): build, test,
   screenshot locally, commit. No deploy.
2. DoraHacks answers once the owner pastes the questions.
3. When the owner chooses a Vercel Pro trial on this team or a second account: **one**
   production deploy from a clean clone of HEAD, verify unauthenticated; if the URL
   changes, update README, SUBMISSION, JUDGES, STATUS, video captions and the claims guard
   in one commit.
4. Re-record the video from the deployed site, then the fresh judge subagent.

## Next action (3 Dec, after the restart, superseded)

1. Wait for the measured fee edge from the replay to decay below the 50 bps margin
   (expected around 10:00–10:30 UTC if the host stays awake); the contract should then
   move the vault back to 0%. Link that cycle and every cycle from 412 to it with
   `scripts/scenarios.py react`.
2. `scripts/collect-evidence.py`, `scripts/claims.py`, README scenario section, gate.
3. Redeploy the dashboard, verify unauthenticated, re-record the video (it has a replay
   scene now) with `--out` under `~/.cache`, not the `/tmp` tmpfs.
4. Fresh judge subagent; fold in confirmed defects. Then the owner submits.

## Next action (2 Dec, superseded)

1. Deploy the corrected dashboard, then re-record the video so the published take uses the
   corrected request-to-proposal caption; refresh its hashes and verify the served file.
2. Run the final judge against the resulting public revision; fold only confirmed defects,
   re-run the three suites and the gate, and commit the report.
3. After **2026-12-03 10:04:29 UTC**, confirm the current Python process has run 24 h
   without a restart (superseded: the mark was not reached; report cycles answered), refresh this file with the passed mark and the final revision, and
   re-check the live video hash. A further process restart moves the mark again.
4. Fill the organizer form completely: revision, builder profile URL, video, and the
   additional questions. The additional questions cannot be edited after submission.


## Blockers

- **The DoraHacks builder profile URL is the owner's to supply.** It is the one required
  field this session cannot derive.
- **The submission itself needs the DoraHacks account.** Everything the form needs is in
  `docs/SUBMISSION.md`; entering it and pressing submit is the owner's action.
- **(Superseded 4 December: the 24 h unbroken-run mark was never reached; uptime is reported from the chain in `docs/UPTIME.md`.)** The 24 h mark was planned as a gate, not a blocker. The current Python process
  started at 10:04:29 UTC on 2 December, after the earlier 06:23 process was superseded;
  it clears 24 h at **10:04:29 UTC on 3 December**, before the 5 December deadline.
- **Coverage is a published limitation, not a blocker.** The contract's safety does not
  depend on the agent answering, and the unanswered windows are in the record with their
  causes.
