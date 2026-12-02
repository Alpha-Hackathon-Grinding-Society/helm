# Independent judge report: Helm

**Snapshot:** 2026-12-02T03:31Z (UTC)
**Live fetch:** 2026-12-02T03:03–03:26Z (UTC); final `/proof.json` generated 03:26:27Z
**Public revision:** `03ba9bb9719382c8190c00677dd4c94af8455a20` — equals `origin/main`, and the raw GitHub README hash (`f03c0c6a…`) matches the local `README.md`.

## Score

| Criterion | Score | One-line judgment |
| --- | ---: | --- |
| **Execution** | **4/5** | Two chains, one `cycleId`, 68 complete cycles, 30/30 live checks and six decisive receipts re-read; the 78% expiry rate and five undiagnosed windows keep it from 5. |
| **Integration** | **5/5** | Reactive is load-bearing: nine subscriptions, a fee edge measured by the contract itself at the block before three vetoes, a real autonomous exit, and bytecode identical to the committed artifact. |
| **Usefulness** | **3/5** | A real risk-allocation problem and an unusually honest, reproducible backtest; it loses 5.15 points to all-lending over 23.5 days in one falling regime, on mock venues. |
| **Craft** | **3/5** | Strong code, tests and reproduction; 14 public factual/stale defects and two dashboard counters that misstate the chain keep it from 4. |
| **Total** | **15/20** | The mechanism is real and well evidenced. The economic case is unproven and the public claims are not yet clean enough to trust without checking. |

## Scope and evidence standard

I scored only what a judge can reach: the public repository at `03ba9bb`, the live dashboard and its `/proof.json`, the public testnets, and commands I ran myself. I did not credit local `.env` state, private logs, or uncommitted work. I read `docs/SCORING.md` and the prior `docs/judge-report.md` only after assigning this score, and used neither as evidence.

Checks performed:

- `git rev-parse HEAD` = `git rev-parse origin/main` = `03ba9bb…`; `git ls-remote origin HEAD refs/heads/main` agrees; raw README SHA-256 matches local.
- Unauthenticated HTTP 200 for `/` (82,248 bytes), `/proof.json` (640,733), `/cycles` (1,106,997), `/policy` (26,127), `/backtest` (421,832) and `/helm-demo.mp4` (2,191,595).
- `cd contracts && forge test` → **56 passed, 0 failed, 0 skipped** (2 suites; includes a 256-run envelope fuzz test).
- `cd agent && ./.venv/bin/python -m pytest` → **118 passed in 13.57s**.
- `cd dashboard && npx tsc --noEmit && npm test` → TypeScript exit 0; **25 tests, 25 pass, 0 fail**.
- `bash scripts/verify-deployment.sh` → **30 checks, all passed**, exit 0.
- `bash scripts/reproduce-backtest.sh` → exit 0 in **4m36.966s**, "reproduced: the fresh metrics match the committed metrics field for field".
- `ffprobe` on the video → 167.36s, 1280×720 H.264, SHA-256 `37cd68070adc236a6d6d0d05478f4f4e79c654c2f37315f7ce206314fae9ea08` (matches `docs/helm-demo.mp4` and `docs/SUBMISSION.md`).
- Six receipts decoded directly on both chains (below); all had status `0x1`.

I did not replay all 317 cycles. I read the six decisive transactions, the 30-check verifier, the committed 317-row record, and the getters at the block before each measured veto. Where a number is quoted, the source is named.

### The snapshot / `stale` rule

At 03:26Z `/proof.json` reported `onChain.cycles = 317`, `cyclesBehindChain = 3`, `stale = false`, with `snapshot.collectedAt = 02:40:01Z`, `ageAtCollectionSec = 994`, `completeAtCollection = true`. The scope text says `stale` is true **only** when the snapshot was already behind when it was collected.

That is disclosed, tested in the dashboard suite ("a snapshot already behind when collected is stale"; "the committed snapshot reports its lag but is not stale for ageing"), and the lag is published next to the boolean. It is **not concealment**. But the boolean is a dodge in effect: for a static bundle it is true by construction and can never turn true as the bundle ages. A reader who sees only `stale: false` is misled; `snapshotCompleteAtCollection` would be the honest name. I did not deduct a point for this alone because `cyclesBehindChain` and `evidenceAgeSec` are in the same object.

## 1. Execution — 4/5

**Earning evidence.** The loop is real on both chains. `agent/ledger/chain-events.jsonl` contains 317 contiguous cycle IDs: 68 complete, 248 expired, 4 rejected, 1 rebalanced, 1 autonomous exit. `verify-deployment.sh` independently checked the five deployed addresses, the enforcer-to-vault/pool/agent wiring, the mirrored envelope (0–4000 bps LP, 1200 bps exit), the lending-rate mirror (300 bps), runtime bytecode equality outside the immutable sites, callback funding, the lREACT reserve (554 calls left), the cron subscription, and the evidence counts — **30/30, exit 0**.

Decisive receipts, all `status 0x1`:

| Case | Transaction | Block | Decoded result |
| --- | --- | ---: | --- |
| Cycle 7 clamp | Lasna `0x0ed24a17a6f20cecf751913755d6aa5b9f0cb0a37c3fb66c3c86f7aaa625cd5f` | 9,432,020 | `ProposalClamped` topic `0xf98f1b25…`; model `0x25c5` = 9,669 bps → final `0xfa0` = 4,000 bps, mask 1 (`LP_ABOVE_MAX`) |
| Cycle 7 money | Base `0xca0880155d019e507a8839536fa67535c0541db91cfab603b71a787a3b46d0ff` | 64,605,222 | `Rebalanced`; `PositionSynced` lpShare 3,999 bps |
| Cycle 19 refusal | Lasna `0x742e4e01c922d498e4a8cc9a774583f4a9a5cb5b5b86c4444e273f8db9033fe2` | 9,443,589 | `ProposalRejected` topic `0xa1f0ce68…`; cycle 19, reason `0x04` = `STALE` |
| Cycle 8 exit | Lasna `0x4111d6ae5548e17a4198c4df4a4f339f8c46053d1cfd53f799f36a22df3b4385` | 9,432,093 | `AutonomousExit`; vol `0x2334` = 9,012 bps, range 4,000 bps |
| Cycle 8 money | Base `0x8256bc064ca65f6adc98dcdae544e18b611772cba42ec72cac8de81f1f9d24e9` | 64,605,613 | `PositionSynced`; lpShare 0, lpValue 0 |

Cycle 19's refusal is genuine staleness, not a synthetic revert: the cycle opened at Lasna block 9,443,001 (`timestamp 1795854807`) and the rejection landed at block 9,443,589 (`1795855444`) — **637 s** against the 600 s window. The proposal was posted at 627.9 s, so the verdict is 10 s after the proposal and still after the window. The receipt is successful; the refusal is an event, not a failed transaction.

**What prevents 5.** Coverage. 248 of 317 cycles (78%) were written off unanswered in 13 windows; only 68 are complete. The nine-page failure record is unusually candid, and the 13 contiguous runs sum exactly to 248 (verified from `chain-events.jsonl`), but 8 windows are diagnoses from operator logs and 5 are explicitly undiagnosed. The system is fragile to DNS, host restarts and RPC timeouts, and the "68 of 69" figure uses a denominator that excludes all 248 failures. The contract's fail-safe expiry is correct design; it is not reliable operation.

**Judgment: 4.** The core execution claim — a model proposes, a contract decides, money moves on the destination chain — is proven by receipts a judge can re-read. The 78% expiry rate is the missing point.

## 2. Integration — 5/5

**Earning evidence.** `HelmReactive` inherits `AbstractReactive`, is deployed on Reactive Lasna (5318007), and is not a forwarder. It holds the envelope, opens cycles from a cron subscription, accepts one proposal per cycle from the registered agent, rejects stale/wrong-cycle/replayed proposals, clamps the share and range, vetoes on a fee edge it measures from pool `Swap` events, and can force LP to zero on volatility without a proposal. The proof lists **nine** subscriptions with topic hashes and emitters, and five authorization rules.

The measured veto is the strongest integration evidence. At the block **immediately before** each verdict, `cast call` returned:

| Cycle | Block read | `feeEdgeMeasured()` | `feeEdgeBps()` | `feeAprBps()` | `feeSamples()` | `volEwmaQ()` | Verdict block / mask |
| ---: | ---: | --- | ---: | ---: | ---: | ---: | --- |
| 307 | 9,731,035 | true | 0 | 33 | 22 | 4,123,539 (412.35 bps) | 9,731,036 / 33 |
| 308 | 9,732,039 | true | 0 | 12 | 22 | 4,123,539 | 9,732,040 / 33 |
| 317 | 9,741,366 | true | 0 | 1 | 22 | 4,123,539 | 9,741,367 / 32 |

The verdict transactions `0x2c5ce411…`, `0x3f8bf936…` and `0x5083ae1b…` all returned status `0x1`; their `ProposalClamped` data shows 9,304 / 9,302 / 3,451 bps → 0. Volatility was 412 bps, far below the 1,200 bps exit, so these were decided on the measured fee edge, not on the volatility path. This is exactly what the README, `JUDGES.md` and `docs/SUBMISSION.md` claim, and it is verifiable at the block before the verdict.

The bytecode check is also real: `verify-deployment.sh` compared the deployed `HelmReactive` (12,529 bytes) and `HelmVault` (11,105 bytes) against the committed Foundry artifacts, byte for byte outside the 100 and 1,120 immutable bytes, and both passed.

**What prevents 6.** Nothing on the integration axis. The venues are mocks, but that is a usefulness limitation, not an integration one; the Reactive contract runs on the real Lasna testnet with real system-contract callbacks and a real callback proxy on Base Sepolia.

**Judgment: 5.** This is the project's strongest criterion. The contract does real work, the measured state is on chain, and the evidence survives a direct read.

## 3. Usefulness — 3/5

**Earning evidence.** The problem is real: a stablecoin holder choosing between lending and LP is chasing a rate that moves, and a user-set envelope enforced by a contract is a plausible product. The backtest is reproducible from a pinned snapshot (`905be61`, SHA-256 `95a9908…`), runs in 4m37s, and matches the committed metrics field for field. The result table is honest and prominent:

| Strategy | Total return | Max drawdown | Trades |
| --- | ---: | ---: | ---: |
| Helm (model + contract) | **−4.96%** | −6.63% | 226 |
| Helm (model alone) | −4.10% | −7.15% | 111 |
| Best rate now | −25.66% | −25.70% | 438 |
| Static 50/50 | −6.68% | −8.42% | 0 |
| **All lending** | **+0.19%** | 0.00% | 0 |
| All LP | −13.56% | −16.91% | 0 |

`/backtest` states the loss in plain language: "Helm loses to doing nothing by 5.15%." The four disjoint sub-windows also show Helm beating best-rate-now in all four, and losing to all-lending in all four. The contract's veto cost **0.86 points** (model alone −4.10 vs model+contract −4.96), and the docs publish that too.

**What prevents 4.** The only out-of-sample evidence is 23.5 days of a single falling-price regime (ETH −25.65%), where the correct answer is obviously to lend. The live run is 100% lending and has produced one executed LP position (cycle 7); the AI's live contribution is mostly overridden. The venues are mock contracts, there are no real users, and the code is unaudited. The product may be a risk-control layer rather than a return engine, but the docs do not measure that value separately. A user choosing between Helm and simply lending has no evidence that Helm is better; on this window it is 5.15 points worse.

**Judgment: 3.** Not 2, because the risk envelope is a real, working control and the honesty about the loss is a product quality. Not 4, because the core economic claim — that this allocation beats the do-nothing substitute — is not demonstrated.

## 4. Craft — 3/5

**Earning evidence.** The codebase is modular and well tested: 56 Foundry tests (including a fuzz test over the clamp envelope and a gas-limit test for the live callback), 118 Python tests, 25 dashboard tests, clean `tsc`, a 30-check live verifier, a one-command backtest reproduction, generated claims/evidence, a bytecode comparator, and a dashboard that reads the chain. The demo video is 167.36s and shows the cycle 7 clamp, the cycle 19 `STALE` refusal, the `ProposalClamped` topic, the dashboard rationale, and the negative backtest. I extracted frames and confirmed each; the SHA-256 matches the committed file.

**What prevents 4.** The public claims are not clean. I found 14 factual or stale defects (below), including a false provenance claim about the verifier re-reading receipts, a video described as v1 when it is v2, test counts that disagree with the suites, and two dashboard counters that misstate the chain. These are not cosmetic: a judge who follows the ten-minute path is told to trust `verify-deployment.sh` for "every full cycle's transaction hashes", and the script does not do that. The code is stronger than the publication around it.

**Judgment: 3.** The engineering craft is high; the judge-facing artifact is not yet internally consistent enough for 4.

## Factual errors and stale claims found

Fourteen itemised defects. "Error" means the statement is contradicted by the repo, the chain, or a command I ran; "stale" means it described an earlier revision and was not updated.

1. **Video provenance is wrong.** `README.md:55` says "The committed recording is of the **v1** run" and describes the v2 recording in the future tense. `README.md:31` says "v2 run"; `docs/SUBMISSION.md:197–203` describes the v2 video; the actual file (SHA-256 `37cd6807…`, 167.36s) shows v2 cycle 7, cycle 19 and the current dashboard. The paragraph is stale.
2. **Allocation MAE is wrong.** `README.md:85` says the model was "off by 41.13% of the vault on average"; `docs/CLAIMS.md:144` says **41.89%**, and `agent/models/metrics.json` has `allocation_mae: 0.4189262310853225`.
3. **"Four moves" undercounts the scripted record by 22.** `README.md:230` says "Four moves in this run were made by the operator"; `deployments/scenarios.json` has **26**, `docs/CLAIMS.md:76` says **26**, `JUDGES.md` says "Twenty-six moves", and `README.md:190` itself says "22 labelled $10 market-maker swaps". The table omits the 22 swaps that produced the measured fee samples.
4. **The 68-cycle breakdown does not add up.** `README.md:146` says 68 complete cycles, "of which 63 were carried out and 5 were refused by rule." The ledger has 63 `no_trade`, **4** rejected cycles and 1 `rebalanced` (63 + 4 + 1 = 68). The fifth rejection event is a second proposal on already-spent cycle 5, not a refused complete cycle; counting it as one of the 68 both double-counts cycle 5 and drops the rebalanced cycle 7.
5. **README test counts are stale.** `README.md:505–506` says "55 tests" (Foundry) and "94 tests" (Python); the suites return **56** and **118**, and `docs/CLAIMS.md:19–20` says 56/118.
6. **JUDGES test counts contradict itself.** `JUDGES.md:39–40` says "107 tests" and "9 tests"; `JUDGES.md:72` says "118 Python, 25 dashboard"; the runs return 118 and 25. The command section is stale.
7. **The claims registry's check count is stale.** `docs/CLAIMS.md:48` says the verifier runs the bytecode checks "as part of its 26 checks"; the script prints **30 checks, all passed**. The registry was generated at revision `86c041d`, two commits before the public HEAD `03ba9bb`.
8. **The verifier does not exit on the first disagreement.** `JUDGES.md:32` says "It exits non-zero on the first disagreement." `scripts/verify-deployment.sh` increments `FAILURES`, continues through all sections, and exits non-zero after the last check. The exit status is right; the "first" claim is wrong.
9. **The verifier does not re-read every receipt, despite two public claims.** `JUDGES.md:30–32` says it re-checks "every full cycle's transaction hashes"; `/proof.json` → `integration.verified.scope` says "receipts are re-read by scripts/verify-deployment.sh". Section 8 of the script (`scripts/verify-deployment.sh:303–349`) only parses `agent/ledger/chain-events.jsonl`. `grep -n 'cast receipt' scripts/verify-deployment.sh` returns nothing. The 68 joins are a structural join over a committed record, not a chain re-read. This is the most material provenance error: I re-read six receipts myself, but the advertised one-command gate does not.
10. **"Cycles acted on 8" is an ID, not a count.** `dashboard/src/app/page.tsx:190–191` renders `<dd>{vault.lastExecutedCycleId}</dd>` under "Cycles acted on". The value is the last executed cycle ID (8); the actual number of rebalances that moved funds is **2** (`/proof.json` → `onChain.rebalanceCount`). A reader sees "8 cycles acted on", which is false.
11. **The `/cycles` badge "1 clamped" contradicts the 64 clamped proposals.** `dashboard/src/app/cycles/page.tsx:45` counts `outcomeOf(c).kind === "clamp"`, and `outcomeOf` returns "no trade" before it checks `evaluated`, so the 63 no-trade vetoes are excluded. The badge reads "1 clamped"; `/proof.json` says `clampedCount: 64`; the README says 64. The label should be "1 clamp executed" or "64 proposals clamped".
12. **A refused proposal is shown with a clamp mask.** The cycle 19 card in the video and on `/cycles` shows "CLAMP MASK 17" next to "refused: STALE". `dashboard/src/app/cycles/page.tsx:145` falls back to `cycle.proposal.expectedClampMask` when there is no on-chain evaluation. No clamp occurred: the receipt contains only `ProposalRejected`. The card should show "—" or "not evaluated".
13. **The cost of the 1.72-point win is understated.** `docs/SUBMISSION.md:119` says the $3,793 rebalance cost "is most of the 1.72 points it wins against static 50/50." $3,793 on $100,000 is **3.79 points**, more than the 1.72-point win; `docs/SUBMISSION.md:254` correctly says the win "is less than its own rebalance cost." The two sentences contradict each other.
14. **"Every number comes from CLAIMS.md" is false.** `README.md:35` says every number is in `docs/CLAIMS.md`. The 41.13% (item 2), the 55/94 test counts (item 5) and the 26-check figure (item 7) are not; the registry has 41.89%, 56/118 and 30. The provenance claim is the root of the drift.

Two further presentation issues, not counted in the 14 because they are definitional rather than false: the `stale:false` boolean discussed above, and the "68 of 69 cycles" framing, which excludes all 248 expiries from its denominator. The underlying counts are published; the framing is flattering.

## Ranked weaknesses

1. **The economic case is unproven (biggest).** Helm loses 5.15 points to all-lending over 23.5 days in one falling regime, and the live run is 100% lending with one executed LP position. The model-alone result (−4.10%) is better than model+contract (−4.96%), so the contract's veto costs 0.86 points on this window. A risk-control product can still be useful, but that value is not measured separately from return.
2. **Coverage and reliability.** 248 of 317 cycles expired unanswered in 13 windows; 5 windows are undiagnosed. The loop is fragile to DNS, host restarts and RPC timeouts, and the 68/317 completion rate is the real operational number.
3. **Public truthfulness.** 14 defects, including a false receipt-provenance claim, a stale video description, stale test counts and two dashboard counters that misstate the chain. The strong on-chain evidence is undercut by claims a judge can disprove in minutes.
4. **Two data models, two labels.** `/proof.json` reports 317 chain cycles and 64 clamps; `/cycles` reports 70 agent-ledger rows and "1 clamped". Neither page explains the relationship, and the homepage turns `lastExecutedCycleId` into a count. This is the same root cause as item 10–12.
5. **Thin live exercise of the model.** The model proposes ~9,300–9,700 bps almost every cycle; the contract clamps to 4,000 or vetoes to 0. Only one proposal led to an LP position. The "AI proposes, contract decides" story is true, but the live AI's decisions are almost always rejected, so the live data says little about the model's allocation skill.
6. **Mock venues and testnet only.** Disclosed everywhere, but it caps usefulness: the lending and LP venues are contracts written for this build, and the fees are scripted. No real funds, no users, no audit.

## What would change the score

- **Usefulness 3 → 4 (2–4 days).** Run the backtest over 6–12 months covering rising, falling and sideways regimes; report all-lending in every window and a risk-adjusted comparison, not just total return. If the product is a risk-control layer, measure the cost of the envelope and the drawdown avoided separately. A real venue or a paper-trading run on a live pool would help more than another 23-day window.
- **Execution 4 → 5 (2–4 days plus a fresh run).** Diagnose the five remaining windows, add a supervisor/health check for DNS and RPC, and run 100+ fresh cycles with >90% completion. The historical 248 cannot be fixed retroactively; a clean new run is the evidence.
- **Craft 3 → 4 (4–8 hours).** Fix the 14 items, add a `scripts/check-claims.py` that greps README/JUDGES/SUBMISSION against `CLAIMS.md` in CI, fix the two dashboard labels, and either make `verify-deployment.sh` re-read the 68 receipts with `cast receipt` or delete the claim. The code is already good enough; the publication is the gap.
- **Integration 5 → 5.** Already maxed. A real venue would raise Usefulness, not Integration.
- **Ceiling:** 18/20 if the three workstreams land; 15/20 on the current public artifact. The single highest-leverage fix is the receipt/provenance claim and the dashboard counters, because they are cheap and they currently make a skeptical judge distrust numbers that are otherwise correct.
