# Helm — self-score

Two scores are recorded here, because the event and the build brief ask different
questions:

1. **The event's rubric** — four criteria, each scored 1–5, equal weight. This is the score
   that decides the round.
2. **The internal benchmark** — the 100-point weighting the build brief set as a stricter
   working target. It is not the event's scoring.

Every score below cites the artefact that earns it. Anything below the maximum carries a
concrete fix, with the work, the cost and the time it would take, and a verdict on whether
it is worth the remaining budget.

**On the design-time score.** The brief asked for a score after design and again at the end.
The design-time score was produced in the working session but was never written to the
repository, so there is no timestamped artefact for it. It is not reconstructed here: a
score with no artefact behind it is a guess, and this file exists to avoid exactly that.
The end score is the citable one, and the design decisions it rests on are in
[`BRIEF.md`](BRIEF.md).

**The independent judge scored the same build 15/20** (Execution 4, Integration 5,
Usefulness 3, Craft 3); its report is [`judge-report.md`](judge-report.md). The self-score
below is the builder's reading of the same evidence and is not a prediction of the event's
result. Where the two differ, the judge's lower score is the one to trust: it was produced
without access to this file's reasoning, and its findings are specific. The self-score was
revised down from 19/20 on 2026-12-01 after the measured veto landed and the coverage
numbers were read again.

---

## 1. The event rubric (1–5, equal weight)

### Execution — 4/5

*Criterion: "Does it run? We want to see the reactive transactions and the callbacks they
trigger on-chain. Entries without them aren't scored further."*

| What the criterion asks for | Evidence |
| --- | --- |
| A running loop, not a recording | The agent process answers live cycles: `agent/logs/agent.log`, `agent/ledger/cycles-v2.jsonl`. The most recent answered cycle is in the ledger. |
| Reactive transactions on chain | `docs/EVIDENCE.md` lists every cycle with the Lasna transaction that opened it and the Lasna transaction that judged it. `agent/ledger/chain-events.jsonl` is the machine-readable copy. |
| Callbacks they trigger | Every judged proposal carries the Base Sepolia transaction the callback produced: the vault's `Rebalanced` or `NoTrade`. `docs/EVIDENCE.md`, result column. |
| Well past the ten-cycle floor | The current run has 174 complete cycles out of 550 opened and is still going, more than ten times the event's minimum; the previous deployment is kept as v1 history in `docs/DEPLOYMENTS.md`. |
| Proof that the deployed code is the committed code | `scripts/verify-bytecode.py` compares the deployed runtime against `contracts/out/…` byte by byte outside the immutable sites, and checks each site holds the expected address. `bash scripts/verify-deployment.sh` runs it with 30 other checks and exits non-zero on any mismatch. |
| A single hash a judge can open | Cycle 7: the model asks for 9669 bps, the contract allows 4000, and the vault moves $40,000 of test funds. Lasna [`0x0ed24a17…`](https://lasna.reactscan.net/tx/0x0ed24a17a6f20cecf751913755d6aa5b9f0cb0a37c3fb66c3c86f7aaa625cd5f) → Base Sepolia [`0xca088015…`](https://sepolia.basescan.org/tx/0xca0880155d019e507a8839536fa67535c0541db91cfab603b71a787a3b46d0ff). |

**Why not 5.** The gate is exercised, not merely satisfied: the record contains clamps, a
refusal, an economic veto, a measured economic veto and an autonomous exit, each on chain
with a hash. The missing point is coverage: 375 of 550 cycles were written off unanswered,
mostly while the host was suspended or offline, or while the history cache was catching up
and the agent correctly refused to post a stale forecast. The contract stayed safe in every one of them, but a user would have seen
long stretches with no new decision.

### Integration — 5/5

*Criterion: "Does the reactive contract do real work, or is it bolted on?"*

The reactive contract is the decision-maker, not a forwarder. `contracts/src/HelmReactive.sol`:

| Work the contract does itself | Test | On-chain evidence |
| --- | --- | --- |
| Decides **when to ask** — a cron tick, a volatility move or a rate move opens a cycle | `test_CronOpensACycle`, `test_RateAndPriceAreObserved` | every `opened` leg in `agent/ledger/chain-events.jsonl` |
| Enforces the user's envelope and clamps an out-of-range proposal | `test_LpShareAboveTheMaximumIsClamped`, `test_LpShareBelowTheMinimumIsClamped`, `test_RangeWidthIsClampedOnBothSides`, `test_MultipleClampsAreCombined` | cycle 7: 9669 → 4000 bps, mask `LP_ABOVE_MAX` |
| Refuses a proposal that is stale, foreign, mismatched, replayed, or arrives with no limits | `test_StaleProposalIsRejected`, `test_ProposalFromAStrangerIsRejected`, `test_ProposalForTheWrongCycleIsRejected`, `test_ReplayIsRejected`, `test_ProposalWithoutLimitsIsRejected`, `test_ProposalPreparedBeforeTheCycleOpenedIsRejected`, `test_PausedVaultRejectsProposals` | cycle 5: refused, `CYCLE_MISMATCH` |
| Rate-limits itself | `test_CronHonoursTheCooldown`, `test_TheOwnerCanExpireAPendingCycle` | the 20 s cooldown in the deployed envelope |
| Skips a move that is not worth the gas | `test_NoTradeBelowTheMinimumTradeSizeIsSkipped` | the `NoTrade` rows in the cycle log |
| Vetoes the liquidity leg when the fee yield it measured does not beat lending | `test_EconomicVetoKeepsTheVaultOutOfLp`, `test_EconomicVetoDoesNotFireWhenFeesBeatLending`, `test_TheFeeWindowStartsWithTheFirstFeeTheContractSees` | cycles 1–6 (nothing measured yet): 9777, 9753, 9713, 9795, 7815 and 7822 → 0 bps, mask `LP_ABOVE_MAX|ECONOMIC_VETO`; cycles 307, 308 and 317–322 (22 fee samples measured, fee APRs 33, 12 and 1 bps against 300 bps lending, volatility 412 bps): 9304, 9302, 3451, 7145, 4950, 7961, 3347 and 2685 → 0 bps, masks 33, 33, 32, 33, 33, 33, 32 and 32, [`0x2c5ce411…`](https://lasna.reactscan.net/tx/0x2c5ce4114a8b8978b19ac441ee58b6fdeda9f982d7e379eee6949ad6d8504d31), [`0x3f8bf936…`](https://lasna.reactscan.net/tx/0x3f8bf936951a07976ce56c4ca60d1a44fe8f085c51f3ee73f51d9cc7a4c4f031), [`0x5083ae1b…`](https://lasna.reactscan.net/tx/0x5083ae1beafa115593c946aca7c2eb635811d8e9f312f7337efc69b2b15046a6), [`0xf454904f…`](https://lasna.reactscan.net/tx/0xf454904fd0bd1cd3d587c4bf07dbe3ea529c5e927174cafef6bf1ca381c2cdd1), [`0x7bbf0582…`](https://lasna.reactscan.net/tx/0x7bbf0582d74147e69a3afc0b0ad73be90a7f3e6f10ee954b5ae127be0bda9dcc), [`0xceddc818…`](https://lasna.reactscan.net/tx/0xceddc818788d10b66d1828024b64cd2b9ee3bcfd66c294f173f6fad18b46f39f), [`0x07f154a0…`](https://lasna.reactscan.net/tx/0x07f154a0f410443915a624c38a7206d5294fea0f8e8508d35c57926988c23de1), [`0x0996d1dd…`](https://lasna.reactscan.net/tx/0x0996d1dd0e850a20b6d0811f2b3ec0b1ac89d3bae77fd3aae4bf74253cc1c45f) |
| Acts **without the model** when volatility breaches the exit level | `test_AutonomousExitWhenVolatilityBreaksTheExitLevel`, `test_AutonomousExitMovesRealFundsOutOfThePool` | cycle 8: 9012 bps of volatility, LP forced to zero, no proposal in the cycle |
| Grades the model's forecast against what actually happened | `test_ForecastIsGradedOnTheNextCycle` | `ForecastGraded` rows in the evidence |
| Moves real funds only through the pinned callback path | `test_EndToEndMoveMovesRealFunds`, `test_TheLiveEnvelopeRebalanceFitsInsideTheCallbackGasLimit` | 2 rebalances in the current record, 1 of which opened an LP position; 4 in the v1 record, 2 of which did |

**The strongest evidence that it is not bolted on** is the week the agent was offline. From
2026-11-17 15:18 UTC to 2026-11-24 20:47 UTC the contract opened 586 consecutive cycles on its
cron subscription, wrote each one off when no proposal arrived inside the freshness window,
and moved no funds. Nothing needed to be switched off or protected by hand. That behaviour is
in the evidence record and is described in [`EVIDENCE.md`](EVIDENCE.md) and
[`CLAIMS.md`](CLAIMS.md).

### Usefulness — 3/5

*Criterion: "Does it solve a problem real users have?"*

The problem is real and measured: a stablecoin holder choosing between lending and
liquidity provision is choosing between a rate that changes hourly and an impermanent-loss
exposure they cannot price. The baseline that real products run — chase the best rate now —
returns **−25.66%** on the evaluated window while paying **$18,863** in costs.

Helm's result, out of sample, on real Base mainnet history:

| Strategy | Total return | Trades | Rebalance cost |
| --- | --- | --- | --- |
| **Helm (model + contract rules)** | **−4.96%** | 226 | $3,793 |
| Best rate now | −25.66% | 438 | $18,863 |
| Static 50/50 | −6.68% | 0 | $0 |
| All lending | +0.19% | 0 | $0 |
| All LP | −13.56% | 0 | $0 |

Helm beats `best rate now` by **20.70 points**, and in **4 of 4** consecutive disjoint
windows. It loses to `all lending` by **5.15 points**, and all four windows were falling
ones. The contract's own economic veto, which is supposed to close that gap, cost **0.86
points** on this window: it halved the liquidity exposure but doubled the trades, and the
whipsaw cost more than the impermanent loss it avoided. That is in the README, the
submission, the generated report and the dashboard, not in a footnote.

**Why not 4.** The only regime evaluated is a falling market, and in that regime the
cheapest strategy wins. Helm loses to `all lending` by 5.15 points, and the independent
judge's reading is that the simplest real substitute beats the product on the evidence
published. The enforced mechanism is real, but a mechanism that costs money against doing
nothing is a risk-control story, not yet a yield story. The build says so in the README, on
the dashboard, in the submission and here.

| Fix | Work | Cost | Time | Worth it? |
| --- | --- | --- | --- | --- |
| Add a second evaluation window in a rising or sideways regime | Find an archive with more than the ~70 days of Base mainnet history available from public RPC (an Alchemy or QuickNode free key covers years), re-run `python -m helm_agent.train` over a date range that includes a rally, and report both regimes side by side | $0 on a free archive tier; a paid key is not needed for one backfill | 3–4 h including the re-run and the doc updates | **Yes, if there is time.** It is the single change that would move this score, and the harness already supports it — only the history file changes. It cannot be done by tuning the existing window, and pretending otherwise would be dishonest. |

### Craft — 4/5

*Criterion: "Readable code, a working demo, and documentation someone else could follow."*

| What the criterion asks for | Evidence |
| --- | --- |
| Readable code | Contracts are split into `HelmTypes`, `HelmReactive`, `HelmVault`, the mock pools and the token; the Python agent is split by concern (`model`, `features`, `policy`, `listener`, `chain`, `backtest`, `train`); the dashboard is two pages of components. |
| A working demo | [The live dashboard](https://helmtheta.vercel.app) reads the chain on every request (`dynamic = "force-dynamic"`, no fixtures, no cache), and the video is a screen recording of it: [`helm-demo.mp4`](helm-demo.mp4), 2 min 08 s, under the three-minute limit. |
| Documentation someone else could follow | `README.md` follows the PRD's order; `docs/ARCHITECTURE.md`, `docs/DEPLOYMENTS.md`, `docs/BENCHMARK.md`, `docs/CLAIMS.md`, `docs/EVIDENCE.md`, `docs/SUBMISSION.md`, `docs/DEMO-SCRIPT.md`, `docs/BRIEF.md` and this file. |
| Tests | 56 Foundry tests (36 on the reactive rules, 20 on the vault's money paths, including a fuzz test over the clamp), 185 Python tests over the model, the policy mirror, the chain decoders, the features, the backtest and the documentation drift guards, the gate's fresh-clone preflight, the explanation layer's failure paths, the restart walk-back, the history replay, the DNS fallback, and 70 dashboard tests (data, integration join, verdict labels, freshness, the answered ratio). |
| Reproducibility | `python -m helm_agent.train` regenerates the backtest; `scripts/collect-evidence.py` regenerates the on-chain record; `scripts/claims.py` regenerates every number; `bash scripts/verify-deployment.sh` checks the live deployment. |
| Licence | MIT, `LICENSE`. |

**Why not 5.** The video is silent and has no narration, so a judge has to read it; the
dashboard's operational envelope is set by a script rather than in the interface; and two
of the twenty-six outage windows (four cycles) have no recorded cause, so the record says
"undiagnosed" rather than inventing one; and the agent runs on a personal laptop with
documented host gaps. The code, the tests and the generated evidence do carry the
build. The independent judge scored Craft 3/5, lower than this self-score; its specific
objections are in the report.

**Caveats that are not hidden.** CI exists and runs the three suites
(`.github/workflows/ci.yml`); the agent is supervised by systemd; the video is silent.

---

## 2. The internal benchmark (100 points)

Weights: Impact on the user 30 · Technical execution 20 · Innovation 15 · Demo and evidence
15 · Product and UX 10 · Sponsor technology use 10.

| Dimension | Weight | Score | Basis (citation) |
| --- | --- | --- | --- |
| Impact on the user | 30 | **20** | The problem is real and the mechanism is enforced (`docs/BRIEF.md`, "the weakest part first"). The measured economics are negative against doing nothing: −4.96% against +0.19% (`docs/CLAIMS.md`). No user research, no payer, no demand test; the independent judge scored this criterion 2/5. |
| Technical execution | 20 | **17** | Two chains, 174 complete cycles out of 550 opened in the live v2 run plus the documented v1 run, bytecode identity proven for both contracts (`scripts/verify-bytecode.py`), 31 live checks (`scripts/verify-deployment.sh`), 311 tests across three suites, and CI that runs all three on every push (`.github/workflows/ci.yml`). Three points off for the 375 cycles written off unanswered, a manual restart history before systemd, and no reorg-awareness. |
| Innovation | 15 | **12** | The split — a network proposes, a contract disposes, and the contract can act with no proposal at all — is a real structural idea, and the field has mostly built circuit breakers instead (`docs/COMPETITIVE-SCAN.md`). It is not a new primitive: clamps and kill-switches exist. |
| Demo and evidence | 15 | **13** | 2 min 08 s video of the live system, per-cycle hashes, a generated evidence file, a dashboard that reads the chain. Two points off: the video is silent, and the market data in the demo is replayed rather than live. |
| Product and UX | 10 | **8** | The dashboard is an instrument panel with real loading, empty and error states, and it works on a phone. Two points off: the envelope is set with `scripts/set-limits.sh`, not in the interface, and there is no deposit or withdraw flow. |
| Sponsor technology use | 10 | **9** | Reactive is load-bearing: the cron subscription is what opens cycles, the cross-chain callbacks are what carry the decision, and the rules run where the user cannot edit them (`docs/ARCHITECTURE.md`). One point off because a keeper bot could reproduce part of the loop, just not inside a second and not without an off-chain watcher. |
| **Total** | **100** | **79** | |

### The gaps, and what closing each would take

| Gap | Lever | Work | Cost | Time | Verdict |
| --- | --- | --- | --- | --- | --- |
| Impact 20 → 30 | A regime where the allocation is worth making, plus one named user who wants it | Backfill a longer history from an archive node and re-run; and ask five stablecoin holders what they do today | $0 for the backfill; user conversations are free | 3–4 h + a week of conversations | **The backfill is worth it** (see Usefulness). The user research cannot be manufactured in the remaining time, and a fabricated answer would be worse than the honest gap. |
| Execution 17 → 20 | Answer every cycle, not only the ones with fresh history | Shorten the history sync or run it on a separate schedule; the contract is already safe, this is agent reliability | 3–6 h including a re-test | $0 | **Worth it after submission, not before.** The fix needs days of observation to prove it, and the current record is honest about the gap. |
| Innovation 12 → 15 | A mechanism nobody else in the field has | E.g. on-chain accountability for the model: stake, slash on measured forecast error, publish a per-model score | Contract work and a new test suite | 8–12 h | **Not worth it.** It changes the product, not the score, at this stage. |
| Demo 13 → 15 | Narration, and a live rather than replayed market leg | Record a voice-over over the existing capture; the explorer leg is already live | $0 (human voice); a TTS engine is absent | 1 h | **Partially worth it** — a human narration would help, but the build machine has no microphone and no synthesiser, and a synthetic voice reading hashes was judged worse than silence. |
| UX 8 → 10 | Set the envelope and move funds from the dashboard | Wallet connect, `setLimits` and `deposit` transactions, a limits form with the same validation the contract applies | $0 | 4–6 h | **Not worth it now.** It is the right next product step, and the current split — a script for the owner, a read-only dashboard for everyone else — is stated plainly in the docs. |
| Sponsor 9 → 10 | Nothing realistic | The one point is the honest cost of a keeper bot existing as an alternative for part of the loop | — | — | **Leave it.** Claiming otherwise would be the kind of padding this file is meant to avoid. |

---

## 3. What the score does not cover

- **Whether the event's judges agree.** This is a self-score against the event's published
  criteria. It is not a prediction.
- **Whether the submission form is complete.** Two fields are the owner's: the builder
  profile URL and the submitted revision. See [`SUBMISSION.md`](SUBMISSION.md).
- **Whether the market result generalises.** It does not, yet: one regime, one pool, one
  70-day history, and the report says so.
