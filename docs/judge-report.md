# Helm — independent judge report

**Judged revision:** `29965726553b5e5ffeec6bf58b7aca3a2df244c3`

**Public remote:** `origin/main` and `git ls-remote` both resolve to the same commit.

**README SHA-256:** `05e25316bf3752285e50e2707d020380238c9da9944a7b100633bc1ef3028153` (matches the raw GitHub file).

**Judged:** 2 December 2026.

**Scope:** the public repository at that revision, the live dashboard over unauthenticated HTTP, the public Base Sepolia and Reactive Lasna chains, and commands run locally. The checkout has uncommitted changes in `agent/data/base_eth_usdc_15m.jsonl`, its `.meta.json`, and `agent/ledger/cycles-v2.jsonl`; those files were not treated as evidence. All ledger readings below use `git show HEAD:`.

## Score

Four equal-weight criteria, each scored 1–5.

| Criterion | Score | Headline |
| --- | ---: | --- |
| **Execution** | **4 / 5** | A real two-chain loop, 31/31 deployment checks, and 73/73 decisive receipts re-read successfully; 23% completion and stale supporting surfaces keep it from 5. |
| **Integration** | **5 / 5** | Nine subscriptions, a non-forwarding enforcer, an on-chain measured veto, an autonomous exit, and position confirmation after the vault acts. This is the strongest part of the entry. |
| **Usefulness** | **3 / 5** | A real risk-control mechanism with unusually honest reporting; the verified economics still lose 5.15 points to all-lending, the safety rule costs 0.86 points, and the evidence is one falling 23.5-day window on mock venues. |
| **Craft** | **3 / 5** | 199 tests, a reproducible backtest, and unusually good documentation, undermined by ten factual or labelling defects in the public proof surface and an incomplete submission document. |
| **Total** | **15 / 20** | |

## What I checked

| Check | Result |
| --- | --- |
| Revision and README hash | Local `HEAD`, `origin/main`, and `git ls-remote` agree on `2996572`; README hash matches GitHub. |
| Six live HTTP paths | `/` 200 (82,131 B), `/cycles` 200 (1,151,441 B), `/proof.json` 200 (663,237 B), `/backtest` 200 (421,832 B), `/policy` 200 (26,127 B), `/helm-demo.mp4` 200 (2,191,595 B). |
| Contract suite | `forge test`: **56 passed, 0 failed** (20 vault + 36 reactive). |
| Python suite | `pytest`: **118 passed** in 19.95 s. |
| Dashboard | `npx tsc --noEmit`: **exit 0**; `npm test`: **25 passed, 0 failed, exit 0**. |
| Deployment gate | `bash scripts/verify-deployment.sh`: **31 checks, all passed, exit 0**; 73/73 decisive receipts re-read, status `0x1`, block matches. |
| Backtest reproduction | `bash scripts/reproduce-backtest.sh`: **exit 0**, 347 s wall; fresh metrics matched the committed metrics field for field, and all six strategy returns/trade counts matched the README and `docs/CLAIMS.md`. |
| Video | Local and remote SHA-256 both `37cd68070adc236a6d6d0d05478f4f4e79c654c2f37315f7ce206314fae9ea08`; 167.36 s, H.264, 1280×720, no audio stream. |
| Live liveness | At verification the enforcer had reacted 261 s earlier (cycle 323), the agent had posted 265 s earlier (Base block 66,314,399), and the evidence snapshot was complete at cycle 322. |
| On-chain record | 322 cycles opened, 73 complete, 69 clamped, 14 economic vetoes, 5 rejected events, 2 rebalances, 1 autonomous exit, 248 unanswered expiries. |

## Execution — 4 / 5

The central claim is true and checkable: Helm really does run a two-chain loop, and the contract really does override the model on chain.

The committed record contains 322 cycles on Reactive Lasna, of which 73 are complete end to end: 68 no-trade decisions, 4 proposals refused by rule, and 1 rebalance that opened a liquidity position. The same record contains 69 clamp events, 14 economic vetoes, 5 rejection events, 2 rebalances that moved funds, 1 autonomous exit with no proposal, and 248 cycles written off unanswered. The live deployment has since advanced to cycle 324, which is evidence that the loop is still running rather than a frozen recording.

The decisive transactions are real and re-readable:

- **Cycle 7, the clamp and the move.** Lasna `0x0ed24a17a6f20cecf751913755d6aa5b9f0cb0a37c3fb66c3c86f7aaa625cd5f` (block 9,432,020) records the model's 9,669 bps cut to 4,000 bps with clamp mask 1 (`LP_ABOVE_MAX`); Base `0xca0880155d019e507a8839536fa67535c0541db91cfab603b71a787a3b46d0ff` (block 64,605,222) books 3,999 bps and emits `PositionSynced`.
- **Cycle 1, the economic veto.** Lasna `0x2e3d770c64dbbf17a904dae5518f25a6a16c4c22de9adda12683219c97fd606c` (block 9,426,027) records 9,777 bps cut to 0 with mask 33 (`LP_ABOVE_MAX`, `ECONOMIC_VETO`).
- **Cycle 19, the stale refusal.** Lasna `0x742e4e01c922d498e4a8cc9a774583f4a9a5cb5b5b86c4444e273f8db9033fe2` (block 9,443,589) records `ProposalRejected` with reason 4 (`STALE`). No evaluation event exists for this cycle.
- **Cycle 5, the duplicate refusal.** Lasna `0xfd23438fdd75877a31cfb49007413aea0a6852367b5a21b5827f53640d50b711` (block 9,432,075) records reason 2 (`CYCLE_MISMATCH`) for the second proposal against an already-spent cycle.
- **Cycle 8, the autonomous exit.** Lasna `0x4111d6ae5548e17a4198c4df4a4f339f8c46053d1cfd53f799f36a22df3b4385` (block 9,432,093) records 9,012 bps of measured volatility and mask 16 (`VOLATILITY_EXIT`); Base `0x8256bc064ca65f6adc98dcdae544e18b611772cba42ec72cac8de81f1f9d24e9` (block 64,605,613) sets the vault to 0 bps LP and emits `PositionSynced`.
- **The measured fee veto.** Cycle 307 (`0x2c5ce4114a8b8978b19ac441ee58b6fdeda9f982d7e379eee6949ad6d8504d31`, block 9,731,036) cuts 9,304 bps to 0 with mask 33 after 22 fee samples measured 33 bps against 300 bps of lending. Cycle 322 (`0x0996d1dd0e850a20b6d0811f2b3ec0b1ac89d3bae77fd3aae4bf74253cc1c45f`, block 9,746,051) cuts 2,685 bps to 0 with mask 32 (`ECONOMIC_VETO`) after the measured edge fell to 1 bps.

The deployment gate is not a documentation check dressed as a test. It re-read 73 decisive receipts from the chains and confirmed status and block for every one. The gas figures also match the receipts: cycle 7 used 429,526 gas and the exit used 258,096 gas, both at 0.006 gwei. The three test suites pass, and the backtest rebuilds the committed metrics from a pinned snapshot.

Why not 5: only 73 of 322 cycles completed (23%). The 248 expiries are disclosed and mostly diagnosed, but five of the thirteen outage windows are still undiagnosed. More importantly for a judge, the supporting surfaces drift: the ledger is missing cycle 207's on-chain evaluation, the dashboard disagrees with itself about the clamp count, and the demo's closing card is 74 cycles behind the submitted snapshot. The core loop works; the operational evidence around it is not clean enough for full marks.

## Integration — 5 / 5

The Reactive integration is genuine and is the best-executed part of the entry.

The enforcer is not a forwarder. It subscribes to nine topics across the two Base Sepolia venues and the vault:

- the LP pool's `Swap` and `FeeRate` events;
- the lending pool's `Rate` event;
- the vault's `Proposal`, `Limits`, `Paused`, `Agent`, and `Position` events;
- the Reactive cron topic.

The committed source subscribes to the eight application topics in `configure()` (`contracts/src/HelmReactive.sol:316-323`) and to the cron topic separately (`:290-291`, `:335`). `/proof.json` lists nine subscriptions with emitters and topic hashes. The deployed runtime is byte-identical to the committed Foundry artifact outside the immutable addresses, so the source and the live contract are the same program.

The contract holds the owner's envelope and applies it itself. It mirrors the vault's limits, reads the lending rate from the pool, measures the fee edge from observed swaps, clamps LP share and range, refuses stale or mismatched proposals, and can force the LP share to zero on a volatility breach (`contracts/src/HelmReactive.sol:725-734`, `:787-790`). `react()` is restricted to the Reactive system contract (`:407`), and the vault only accepts a position after the enforcer's callback, then emits `PositionSynced` so the enforcer can reconcile (`contracts/src/HelmVault.sol:355-392`; enforcer comment at `:759`).

The on-chain sequence proves the integration rather than merely describing it: the model proposed 9,669 bps, the Lasna contract clamped to 4,000, the Base vault executed 4,000 and booked 3,999, and the enforcer saw the confirmation. The measured veto then fired fourteen times in total, eight of them on the measured path after the fee sampler was armed. The autonomous exit is a second, proposal-free path: volatility 9,012 bps produced a direct 0 bps instruction and a confirmed vault move.

The caveat is scope, not depth: the Base venues are mocks written for this build. That limits what the result says about a production Uniswap deployment, but it does not weaken the Reactive integration itself. On the integration criterion, this is a 5.

## Usefulness — 3 / 5

The honest reporting is admirable, and the risk-control mechanism is real. The product economics are not there yet.

On the 23.52-day evaluation window (real Base mainnet ETH/USDC 5 bp history, $100,000 capital, 300 bps lending, 5 bps per rebalance), the committed metrics give:

| Strategy | Return | Trades |
| --- | ---: | ---: |
| Helm, model + contract | **−4.96%** | 226 |
| Model alone, no contract veto | −4.10% | 111 |
| All lending | **+0.19%** | 0 |
| All LP | −13.56% | 0 |
| Static 50/50 | −6.68% | 0 |
| Best rate now | −25.66% | 438 |

Helm beats `best rate now` by 20.70 points, all-LP by 8.60 points, and static 50/50 by 1.72 points. It loses to all-lending by **5.15 points**. The contract's own economic veto made the result worse by 0.86 points: it cut average LP exposure from 37.6% to 17.0%, but doubled trades from 111 to 226 and added about $2,764 of rebalancing cost.

That is not a footnote; it is the product's central economic result. A stablecoin holder who wants a return could have stayed in lending and done better with no model, no cross-chain callbacks, no liveness risk, and no smart-contract risk. The entry says this plainly, which is to its credit, but honesty does not convert a negative result into usefulness.

The evidence is also narrower than the "4 of 4 windows" framing suggests: those four windows are sub-periods of the same falling 23.5-day regime, not four independent market environments. The README itself says every one of the four was a falling window. There is no out-of-sample bull or range-bound test, no external user, and no evidence that anyone would choose this over lending. The venues are mocks, so the live loop demonstrates mechanics, not executable economics.

A 3, not a 2, because the underlying pattern — an owner-set envelope that an agent cannot exceed, enforced by a contract that can also act without the agent — is genuinely useful infrastructure. The entry proves that pattern on chain, and a stablecoin holder who wants to delegate allocation under hard limits has a working control, not a mock-up. A 3, not a 4, because the only verified economic result loses to the do-nothing substitute, the value of the control is not measured separately from return, and the evidence covers one falling regime on mock venues.

## Craft — 3 / 5

The engineering craft is high: 56 Foundry tests, 118 Python tests, 25 dashboard tests, a clean TypeScript build, a one-command deployment verifier that re-reads receipts, a one-command backtest reproduction that compares metrics field by field, a generated claims registry, a live dashboard, and a 167-second demo with a matching hash. The README and `JUDGES.md` are unusually candid about the losing backtest, the mock venues, the 248 expiries, and the absence of an audit.

The public proof surface does not match that standard. Ten factual or labelling defects are listed below, and the submission document still contains blank required fields. The most serious is not cosmetic: the demo and the current cycle page present a refused proposal as a contract clamp, with an enforced value and a clamp mask the contract never produced. That is the exact safety story the entry is selling, so an error there costs more than a typo in a README table.

A 3 is a competent, well-tested build whose public artifacts need a correction pass. It is not a 4 because the errors are concentrated in the evidence a judge is told to check, and it is not a 2 because the underlying code, tests, and reproduction machinery are strong.

## Defects

### Factual and label defects

1. **A refused proposal is rendered as a clamp. (High)**
   On `/cycles`, cycle 19 shows `rejected` in the badge and `refused: STALE` in the reasons, but the split bar says “clamped by contract” and the table says “enforced 0.00%” with a 40.00% range. The contract never evaluated this cycle; there is no `evaluated` event. The 0.00% and 40.00% values are the agent's *expected* values, not on-chain results (`dashboard/src/app/cycles/page.tsx:98-107`; `dashboard/src/components/split-bar.tsx:35,84`; the overview has the same fallback at `dashboard/src/app/page.tsx:362,382`). In the committed video at 120.0 s, the same row shows **“CLAMP MASK 17”**, **“ENFORCED 0.00%”**, and “clamped by contract” next to `ProposalRejected`. Mask 17 is the agent's expected mask; the contract emitted no mask for cycle 19. The current page has corrected the mask cell to “—”, but the bar and the enforced/range values remain wrong.

2. **The dashboard reports two different clamp counts. (Medium)**
   The live home page says **“Clamped by contract 68”**; `/cycles` says **“69 proposals clamped on chain”**; the committed chain record contains 69. The home page counts the agent ledger (`dashboard/src/app/page.tsx:103-111,310-311`), and `agent/ledger/cycles-v2.jsonl` is missing cycle 207's `chain.evaluated` even though the chain record has it (mask 17, no-trade). A judge sees two different totals on two pages of the same dashboard.

3. **“Last cycle enforced #8” is not the last enforcement. (Medium)**
   The home page labels `vault.lastExecutedCycleId` as “Last cycle enforced” (`dashboard/src/app/page.tsx:190-191`). The vault variable records the last cycle that produced an execution callback; cycle 8 was the autonomous exit. The contract evaluated and clamped proposals through cycle 322 (69 clamp events). The label makes a 316-cycle gap look like the enforcer stopped, when what stopped was position-changing execution.

4. **The video's closing card is stale and undated. (Medium)**
   At 165 s the card says **“248 cycles on chain: 52 complete, 49 clamped, 4 refused, 1 autonomous exit.”** The submitted snapshot is **322 / 73 / 69 / 5 / 1**, and the live dashboard has advanced further. The video hash matches the committed file, so this is the intended artifact, not a corrupted upload. A demo naturally records an earlier moment, but the card carries no “as of” timestamp, so a judge comparing it with the submission sees a 74-cycle discrepancy.

5. **`docs/CLAIMS.md` names the wrong revision. (Medium)**
   The file says it was generated from revision `1f6693108eb1b8d9f38f8e541516eda303195c0f` (`docs/CLAIMS.md:5,9`). At that revision the registry says 317 cycles, 68 complete, 64 clamped, 9 vetoes, and a 56 s median. The current file says 322, 73, 69, 14, and 55 s. The current contents match the submitted artifacts, but the stated revision does not; the provenance row is false.

6. **README says “Thirty checks”; the script reports 31. (Low)**
   `README.md:505` says thirty. `scripts/verify-deployment.sh` prints `31 checks, all passed` and exits 0.

7. **README misdescribes what the backtest script writes. (Low)**
   `README.md:374-378` says the script “writes `agent/models/metrics.json` and `docs/BENCHMARK.md`.” By default it writes both to a temporary directory; only `--write-repo` writes them into the repository, and it never overwrites the committed model weights (`scripts/reproduce-backtest.sh:16-20,55-59,62-69`). A judge following the README may look for files that were deliberately not changed.

8. **README says all thirteen outage windows have a recorded cause. (Medium)**
   `README.md:164-165` says “thirteen windows, each with its cause recorded in `deployments/outages.json`.” The file contains **8** windows with causes; five are undiagnosed and absent. The README's own table at line 154 says “eight with a recorded cause, five not yet diagnosed,” and the later prose says the other five are “listed as undiagnosed rather than guessed.” The sentence at 164-165 contradicts the rest of the document.

9. **README's median open-to-proposal time is 56 s; the committed record gives 55 s. (Low)**
   `README.md:155` says 56 s. Over the 73 complete cycles in `git show HEAD:agent/ledger/chain-events.jsonl`, `posted.proposedAt − opened.openedAt` has middle values 55 and 55, so the median is **55 s**. `docs/CLAIMS.md:67` and `docs/SUBMISSION.md` say 55 s. This is a stale one-second discrepancy, not a substantive error, but it is a factual claim.

10. **`/proof.json` mixes ledger and chain counts without an explicit scope label. (Low)**
    `cycles.executedCount` is **1** and `cycles.clampedCount` is **68**, while `onChain.rebalanceCount` is **2** and `onChain.clampedCount` is **69** (`dashboard/src/app/proof.json/route.ts:126-142`). The `cycles` block carries `ledger: agent/ledger/cycles-v2.jsonl`, and `onChain` is clearly chain-scoped, so the numbers can be reconciled. But the same field names invite a reader to conclude that a rebalance is missing. A `scope` string on `cycles`, as the `verified` block already has, would remove the ambiguity.

### Submission-readiness gap

11. **The submission document still contains blank required fields. (High for readiness)**
    `docs/SUBMISSION.md:3-8` has two unchecked “Still to fill” items: the submitted repository revision and the DoraHacks builder profile URL. Line 160 leaves the revision as “Filled at submission time…”, and line 208 says `TO BE FILLED AT SUBMISSION`. The document itself says the two fields “must not be submitted in that state.” This may have been filled in the external DoraHacks form, which I cannot see; in the public repository at the judged revision, it is incomplete.

**Defect count: 11 — ten factual or labelling defects and one submission-readiness gap.**

## Unverifiable or not credited

- **Base mainnet data provenance.** I reproduced the backtest from the pinned snapshot and checked its SHA-256, but I did not re-derive the 7,822 fifteen-minute bars from an independent Base mainnet indexer. The snapshot and the pool address are in the repository; the data's external provenance is taken on trust beyond the hash.
- **Live agent inference and paid explanations.** I observed posted proposals and the explanation text in the ledger, but I did not trigger a fresh cycle or call the Anthropic/Kite endpoint. The claim that the language model writes explanations only is consistent with the code and ledger, not independently exercised.
- **The nine Lasna subscriptions.** The committed source, the bytecode match, and the observed reactions establish the subscription design; I did not enumerate Lasna's subscription registry directly. The behavioural evidence is strong, but the count itself is from the source and `/proof.json`.
- **Future runway.** The verifier read 7.022875 lREACT, about 540 calls at the contract's 0.013 lREACT budget. The 561-call reading in `JUDGES.md` is plausible as an earlier reading, but “2–5 days” is an estimate, not an observed multi-day run.
- **Causal claims about the scripted market.** The 26 operator moves are in `deployments/scenarios.json`, and the contract reactions are on chain. I did not model the counterfactual that the 22 ten-dollar swaps “brought volatility under the exit.”
- **External submission fields.** I cannot verify what was entered in the DoraHacks form; I can only report that the public repository's submission document is blank in two required places.
- **Production safety.** The contracts are unaudited and hold mock assets on testnets. Nothing here supports a real-money safety claim.

## Verdict

This is a real, working, sponsor-native build with an unusually honest evidence trail. The cross-chain enforcement loop is the part that stands out: the model proposes, the contract disposes, and the receipts show both the clamp and the resulting vault move. The deployment gate and the reproducible backtest are stronger than most hackathon submissions.

The weakness is the product case. The deployed strategy loses to simply lending, the safety rule costs money on the one window tested, and the evidence covers a single falling market with mock execution venues. The public proof surface also has ten factual or labelling defects, including the one that matters most: a refused proposal is displayed as a clamp in the demo and in part of the live dashboard. The blank submission fields compound that.

**Score: 15 / 20.** Execution 4, Integration 5, Usefulness 3, Craft 3. The first fixes should be the refused-proposal rendering, the two dashboard clamp counts, the stale demo card, the `CLAIMS.md` revision line, and the blank submission fields—not more features.

## Cross-check after scoring

I read `docs/SCORING.md`, `docs/BENCHMARK.md`, and the prior `docs/judge-report.md` only after assigning the scores above.

- `docs/BENCHMARK.md` confirms the strategy table and the 0.86-point cost of the veto; it does not change the usefulness score.
- `docs/SCORING.md` self-scores the event rubric at 16/20 (Execution 4, Integration 5, Usefulness 3, Craft 4). The one-point difference is Craft: the self-score acknowledges the silent video and the undiagnosed windows, while this report also finds the refused-as-clamped display, the two clamp counts, and the other public-surface defects.
- `docs/SCORING.md` also cites a 12/20 independent score. The prior report committed at `HEAD` (for revision `03ba9bb`) scored 15/20 (4/5/3/3), so that comparison line is older than the report it points at. I have not counted this in the eleven defects because it is a self-score artifact rather than a claim in `README.md`, `JUDGES.md`, or `docs/SUBMISSION.md`; it is still stale public documentation.
