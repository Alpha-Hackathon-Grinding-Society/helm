# Independent judge report: Helm

**Judgment snapshot:** 2026-12-01, approximately 05:31–05:53 UTC

**Live proof fetched:** 2026-12-01T05:52:30.754Z

**Public repository inspected:** [`c7246d88fac065f64ffaba72c51abdda7927f7df`](https://github.com/Alpha-Hackathon-Grinding-Society/helm/commit/c7246d88fac065f64ffaba72c51abdda7927f7df)

## Score

| Criterion | Score | Judgment in one line |
| --- | ---: | --- |
| **Execution** | **3/5** | The two-chain system is real and the live agent was answering again, but the public repository and the proof/evidence bundle do not currently describe one coherent, fresh artifact. |
| **Integration** | **4/5** | Reactive is load-bearing: the contract opens cycles, judges proposals, clamps them, refuses them, invokes cross-chain callbacks, and can exit without the model; however, the on-chain economic-veto evidence does not yet exercise a measured fee edge. |
| **Usefulness** | **2/5** | The allocation problem is plausible and the backtest is reproducible, but on the evaluated data Helm loses to the simplest substitute—always lending—and the venues are mocks on a testnet. |
| **Craft** | **3/5** | The code is modular, well tested, reproducible, and unusually candid about failures; the judge-facing release is materially stale, internally inconsistent, and unfinished. |
| **Total** | **12/20** | Strong mechanism and engineering evidence, but not yet a proven, coherently published product. |

## Scope and evidence standard

I scored the artifact a judge can actually access: the public GitHub repository, the live dashboard and its machine-readable proof, and the two public testnets. I also read both chains directly and decoded representative transactions. I did **not** give public-artifact credit merely because a newer implementation existed in a private working tree.

The evidence boundary matters here because Helm changed substantially during the review:

- The public repository's `main` was still [`c7246d8`](https://github.com/Alpha-Hackathon-Grinding-Society/helm/commit/c7246d88fac065f64ffaba72c51abdda7927f7df), dated 2026-11-25. At judgment time it was **37 commits behind** the local branch being worked on.
- The [live dashboard](https://helm-dashboard-six.vercel.app), [live `/proof.json`](https://helm-dashboard-six.vercel.app/proof.json), and the current v2 contracts on Lasna and Base Sepolia had moved on to a different deployment and a different evidence set.
- I treated newer local-only work as **unpublished**. For example, I independently ran the local 56 Foundry tests, 107 Python tests, 20 dashboard tests, and the backtest reproduction script. Those results establish that the unpublished work is real, but they do not make the missing public files or commands available to a judge.

Claims that I could not verify from a public source or a direct chain read were not credited. In particular, I did not infer production use, real-money returns, user demand, or security from the existence of a model and a dashboard.

### Public and live sources checked

| Source | What it establishes |
| --- | --- |
| [Public repository at `c7246d8`](https://github.com/Alpha-Hackathon-Grinding-Society/helm/tree/c7246d88fac065f64ffaba72c51abdda7927f7df) and its [raw README](https://raw.githubusercontent.com/Alpha-Hackathon-Grinding-Society/helm/c7246d88fac065f64ffaba72c51abdda7927f7df/README.md) | What a judge cloning the repository would receive. The raw README's SHA-256 was independently matched to the local `origin/main` copy. |
| [Live dashboard](https://helm-dashboard-six.vercel.app), [`/proof.json`](https://helm-dashboard-six.vercel.app/proof.json), and [video](https://helm-dashboard-six.vercel.app/helm-demo.mp4) | The currently deployed judge experience. All three returned unauthenticated HTTP 200. |
| Reactive Lasna RPC `https://lasna-rpc.rnk.dev` and Base Sepolia RPC `https://base-sepolia-rpc.publicnode.com` | Chain IDs, deployed code, wiring, limits, balances, cycle counters, event logs, and receipt status. |
| [v2 enforcer](https://lasna.reactscan.net/address/0xcc7F393dB71703D3E1124863fC57C9445F0De211) and [v2 vault](https://sepolia.basescan.org/address/0x4211cCccaC705Cb185B19669D626Fd2f93122E98) | The contracts behind the current dashboard: Lasna chain ID 5318007 and Base Sepolia chain ID 84532. |
| Public explorer transaction links below | That the decisive clamp, refusal, economic veto, callback, and autonomous exit actually landed as successful transactions. |

## 1. Execution — 3/5

### Evidence that earns the score

**The deployed loop is real, not a fixture.** The live proof's RPC read at 2026-12-01T05:52:30.754Z showed:

- enforcer `0xcc7F…De211` on Lasna at cycle **249**, subscribed to cron, not paused, with limits set;
- vault `0x4211…e98` on Base Sepolia at requested cycle **249**, with **100% lending / 0% LP**, last executed cycle 8, and about **126,965 USDC** of mock value;
- nine declared event subscriptions, five callback/authorization rules, and **45 of 45** committed chain-record cycles structurally joined across origin, proposal, evaluation, callback, and confirmation.

The direct verifier agreed on almost every deployment property. It found code at all five deployment addresses, matched the enforcer to the vault, pools, and agent, matched the vault/enforcer risk envelopes and the 300 bps lending-rate mirror, and found the deployed `HelmReactive` and `HelmVault` runtimes identical to the committed artifacts outside their documented immutable address sites. It also found no callback debt, a funded vault and agent, a healthy Reactive reserve, no network debt, and an active cron subscription.

Representative transactions were independently decoded and had successful receipt status:

| Case | Evidence |
| --- | --- |
| Model proposal clamped | Cycle 7 proposed **9,669 bps**; the contract allowed **4,000 bps** and emitted `LP_ABOVE_MAX`: [Lasna `0x0ed24a…`](https://lasna.reactscan.net/tx/0x0ed24a17a6f20cecf751913755d6aa5b9f0cb0a37c3fb66c3c86f7aaa625cd5f). The vault then moved test funds through the callback and booked 3,999 bps after integer rounding: [Base `0xca0880…`](https://sepolia.basescan.org/tx/0xca0880155d019e507a8839536fa67535c0541db91cfab603b71a787a3b46d0ff). |
| Proposal refused | A registered-agent proposal for the already-spent cycle was refused with `CYCLE_MISMATCH`: [Lasna `0xfd2343…`](https://lasna.reactscan.net/tx/0xfd23438fdd75877a31cfb49007413aea0a6852367b5a21b5827f53640d50b711). |
| Contract acted without the model | At 9,012 bps of measured volatility, the enforcer opened an autonomous exit with no proposal: [Lasna `0x4111d6…`](https://lasna.reactscan.net/tx/0x4111d6ae5548e17a4198c4df4a4f339f8c46053d1cfd53f799f36a22df3b4385). The vault moved the LP position to zero: [Base `0x8256bc…`](https://sepolia.basescan.org/tx/0x8256bc064ca65f6adc98dcdae544e18b611772cba42ec72cac8de81f1f9d24e9). |
| Economic-veto path exercised | Cycle 1 proposed 9,777 bps and was reduced to zero with the `LP_ABOVE_MAX | ECONOMIC_VETO` mask: [Lasna `0x2e3d77…`](https://lasna.reactscan.net/tx/0x2e3d770c64dbbf17a904dae5518f25a6a16c4c22de9adda12683219c97fd606c). The significance and limitation of this case are discussed under Integration. |

The current committed chain record contains 45 complete cycles, 42 clamps, four refusals, two fund-moving rebalances, and one autonomous exit. That comfortably clears a ten-cycle floor and includes the non-happy paths, not only no-trades.

### Why this is not 4/5

**The judge-facing proof was stale at the exact judgment snapshot.** The live `/proof.json` itself set `cycles.freshness.stale` and `onChain.stale` to `true`. Its materialized chain record stopped at cycle **190** while the live chain was at **249**, so it reported `cyclesBehindChain: 59`; its agent ledger had a 62,885-second-old last answer and was also stale. The proof was therefore describing a stopped or recovered subsystem, not the current chain state, even though its separate live RPC block was current.

The current verifier made the mismatch explicit: **30 checks, one failed**—“the evidence file ends at cycle 190 but the enforcer is at cycle 248.” Importantly, this was not simply a dead chain: during the same run, the enforcer had reacted 28 seconds earlier and the agent had posted a proposal one second earlier. The defect was the stale materialized proof/evidence, not a dead contract. The same gate had passed 30/30 earlier in the review at cycle 194, but only while the lag remained within its five-cycle tolerance. A continuously running system therefore generated a failing judge gate as it advanced.

There is a second execution-level inconsistency: the public README identifies the historical v1 enforcer `0xf24f…` and vault `0x9ED8…`, while the live dashboard and `/proof.json` identify v2 `0xcc7F…` and `0x4211…`. A judge following the public README and a judge opening the live dashboard are therefore following different deployments.

### Execution judgment

Helm is more than a mock or recording, and the decisive transactions really exist. It is not yet a **4** because the current public/proof artifact fails to remain synchronized with the live run, and the public repository points at a different deployment.

## 2. Integration — 4/5

### Evidence that earns the score

This is the strongest part of Helm. The Reactive contract is not a cosmetic subscriber in front of an off-chain bot:

- It owns the pending-cycle and freshness state and decides when a proposal is acceptable.
- It applies the owner's LP-share, range-width, volatility-exit, and minimum-trade rules.
- It can reject a proposal without asking the vault to act.
- It invokes the vault through the pinned Reactive callback path.
- The vault accepts money-moving authority only from the pinned callback proxy/enforcer and only for a newer, unspent cycle.
- It can move funds with no model proposal at all during a volatility breach.
- It mirrors the position only after `PositionSynced`, rather than assuming a callback succeeded.

The current proof's integration block enumerates **nine subscriptions**—LP `Swap` and fee-rate updates, lending-rate updates, vault proposal/limits/pause/agent/position events, and the cron tick—and **45 complete cross-chain joins**. The clamp, refusal, autonomous exit, and callback transactions above show the same behavior directly on chain.

### What prevents a 5/5

**The six recorded economic vetoes do not prove the measured-edge behavior the rule is advertised to perform.** All six vetoes are cycles 1–6. Direct chain timestamps show their evaluations at Unix times 1795836411 through 1795842049. The first LP-pool `Swap` was not until Base block **64,602,882**, timestamp **1795842445** ([swap transaction `0xa714d4…`](https://sepolia.basescan.org/tx/0xa714d4761c159f52069278b8b515a6220c382644a9cf2f0463a78c0f6972a08e)). Cycle 7, after that swap, was allowed to open the LP position.

That ordering matters because the contract increments `feeSamples` only after observing a qualifying swap, and `feeEdgeMeasured()` is false while `feeSamples == 0`; an unmeasured edge is represented as zero and therefore fails the veto threshold. The six on-chain vetoes exercised the **safe unmeasured-edge path**, not a positive measured fee edge losing to lending. The contract logic and rule are real, and the veto is evaluated in the backtest, but the current live record does not yet show the distinctive “measured edge, but lending was better” case. This is why the on-chain claim is weaker than the integration deserves.

The execution venues are also Helm's own mock token, mock LP pool, and mock lending pool. The cross-chain control flow is genuine; the financial integrations are not.

### Integration judgment

Reactive does real, consequential work and the contract genuinely disposes of the model's request. **4/5** is warranted. A 5 would require at least one public, independently readable case in which a **measured positive fee edge** is rejected because it does not beat lending, plus evidence of more economically active cycles.

## 3. Usefulness — 2/5

### Evidence that earns the score

Helm addresses a coherent problem: a stablecoin holder must choose between lending and liquidity provision while avoiding an allocation outside a fixed risk envelope. The project uses real Base-mainnet ETH/USDC Uniswap v3 history for the backtest and publishes unfavorable comparisons rather than hiding them. The metrics are present in the public live proof, and I reproduced the pinned run field-for-field on the unpublished local branch.

The current v2 backtest reports:

| Strategy | Total return | Trades | Rebalance cost |
| --- | ---: | ---: | ---: |
| **Helm (model + contract rules)** | **−4.96%** | 226 | $3,793 |
| Helm (model alone) | −4.10% | 111 | $1,029 |
| Best rate now | −25.66% | 438 | $18,863 |
| Static 50/50 | −6.68% | 0 | $0 |
| **All lending** | **+0.19%** | 0 | $0 |
| All LP | −13.56% | 0 | $0 |

*Correction (2026-12-01): the All LP row's rebalance cost was originally printed as $363.
The metrics file records $0.00 because that strategy never rebalances; the other cells
are unchanged. The report is otherwise published as written.*

Helm beats the named “best rate now” substitute by 20.70 percentage points, and it beats a static 50/50 split. That is a real comparison, not a missing baseline.

### What prevents a 3/5

**The simplest real substitute beats the product by 5.15 points.** On the evaluated window, all lending returned +0.19% while the deployed Helm policy returned −4.96%. The contract's economic veto made that result worse, not better: adding it cost 0.86 points, doubled trades from 111 to 226, and added $2,764 in rebalance cost. The model's held-out allocation MAE is **41.89%** of the vault, so the model is frequently wrong and the contract is doing much of the allocation work by clamping it.

The evidence covers one roughly 23.5-day evaluation region, and the four consecutive out-of-sample windows all fall. Helm beats all lending in **0 of 4**. That is honest and useful disclosure, but it means the report has not demonstrated value in the regime in which a user would actually deploy an allocation model.

The live record reinforces the concern economically: 42 of 45 complete cycles were clamped, only two rebalances moved funds, and only one opened an LP position. Most of the demonstrated behavior is “refuse/no-trade,” not successful value creation.

Finally, the deployed funds and venues are testnet mocks. There is no mainnet deployment, real lending venue, real LP position, user deposit/withdrawal flow, demand test, or evidence that a user would pay for this control layer. The public submission explicitly acknowledges these limits, which is a credibility strength, but it does not turn the prototype into a demonstrated user solution.

### Usefulness judgment

The problem is real and the measurements are honest, so this is not a 1. But **2/5** is the right score: Helm has not shown that its allocation policy beats the relevant do-nothing substitute, and the live financial environment is mock-only.

## 4. Craft — 3/5

### Evidence that earns the score

The implementation has several genuine craft strengths:

- Contracts are separated into types, enforcer, vault, and mocks; the agent is separated into model, features, policy, listener, chain, backtest, and training concerns.
- On the unpublished local branch, I ran **56/56 Foundry tests**, **107/107 Python tests**, and **20/20 dashboard tests**, all passing. The Foundry suite includes a fuzz test over the clamp envelope.
- The pinned backtest reproduction produced the committed metrics field-for-field and made the exact history snapshot and SHA-256 explicit.
- The claims registry is generated from artifacts rather than hand-written, and the live dashboard reads the chains rather than serving fixtures.
- The project discloses outages, unanswered cycles, scripted market moves, mock venues, unaudited code, the negative backtest result, and the economic veto's cost.
- The public video is genuinely only 164.92 seconds. I downloaded the live file and the file committed at public `main`; both had SHA-256 `bf2d04cb05b1df148e91a9d8e481a692a87b90a8cb30f18f0e170c49f21955ae`.

### What prevents a 4/5

**The public release is materially behind the live release.** Public `main` is 37 commits behind the local branch. The public tree lacks `JUDGES.md`, `docs/SECURITY.md`, `scripts/reproduce-backtest.sh`, `.github/workflows/ci.yml`, and the current dashboard integration-proof implementation. The public proof route has no `integration` block even though the deployed proof does. The public README also says the model is a “PyTorch network,” while the public `agent/pyproject.toml` depends on NumPy and the public `model.py` implements a NumPy MLP. That is an avoidable factual mismatch in the primary judge entry point.

**The demo is a recording of the old run.** The live and committed video are byte-identical, but their frames show v1: 153 cycles, model accuracy 71.02%, backtest −4.26%, and best-rate-now −19.18%. The current v2 proof reports a different deployment, 45 complete chain cycles, −4.96%, and −25.66%. The newer local submission text explicitly marks the v2 recording as pending, but that disclosure is not public.

**Submission and documentation are not coherent enough to hand to a judge.** The public submission still leaves the repository revision and builder profile URL to be filled in. Even the newer unpublished documents had conflicting counts at the snapshot: the README said 55 Foundry and 94 Python tests while the generated claims registry and actual runs said 56 and 107; `JUDGES.md` still said “9 dashboard tests” in its command section while its score table said 20. The live proof's stale-state flags and failing current gate compound this problem.

### Craft judgment

The code and evidence machinery are better than a typical hackathon submission. The release process and public documentation are not yet good enough for a 4: a judge cannot clone the public repository, reproduce the deployed v2 artifact, and watch a current demo without encountering material contradictions.

## Ranked weaknesses

1. **The public repository does not match the live deployment.** It is 37 commits behind, points to v1 addresses and metrics, lacks the current proof/integration/reproduction artifacts, and contains a model-framework misdescription. This undermines both execution and craft at the moment of judging.
2. **Helm loses to doing nothing.** All lending returned +0.19% versus Helm's −4.96%; the veto cost 0.86 points, allocation MAE was 41.89%, and every evaluated window fell. There is no demonstrated regime or user workflow in which the allocation policy adds value.
3. **The distinctive measured-economic-veto behavior is not demonstrated on chain.** All six live vetoes occurred before the first swap, so they used the unmeasured-edge safety path rather than rejecting a positive measured fee edge that failed to beat lending.
4. **The live proof/evidence becomes stale as the system runs.** At judgment time it lagged the chain by 59 cycles, marked itself stale, and caused the repository's own 30-check gate to fail 1 check even though the agent was answering again.
5. **The demo and submission are not release-ready.** The video shows v1, while the public submission still has required fields unfilled and the newer v2 video is explicitly pending.

## What would raise the score, in order

1. **Publish one coherent, continuously fresh v2 judge bundle.** Push the exact v2 revision; make the README, deployment record, proof route, integration proof, claims registry, submission text, and demo all describe that same revision and deployment. Regenerate the chain record and agent ledger before every judge-facing snapshot, and make the current 30-check gate return 30/30 rather than relying on a five-cycle tolerance. This could move **Execution from 3 to 4** and **Craft from 3 to 4**.
2. **Demonstrate positive utility against the actual substitute.** Evaluate enough history to include rising and sideways regimes, report `all lending` in every window, and either show Helm beating it after costs or narrow the product claim to a risk-control feature whose value is separately measured. A real venue, real-funds test, and at least one actual user workflow would strengthen the case further. This is the clearest path from **Usefulness 2 to 3**.
3. **Exercise and publish the measured economic veto.** Generate real swap flow, wait until `feeEdgeMeasured()` is true, and publish a transaction in which a measured fee edge is below lending and the contract vetoes it. Also show more economically active rebalances rather than mostly clamps/no-trades. This could move **Integration from 4 to 5**.
4. **Replace the demo and finish the submission.** Record the current v2 deployment, remove stale v1 metrics from the story, and fill the revision, builder-profile, and video fields before submission. This supports the Craft increase but should follow the coherent release.

## Bottom line

Helm demonstrates a serious and technically interesting control architecture: the contract has real authority over the model, the cross-chain callbacks and autonomous exit are verifiable, and the project is refreshingly honest about bad results. It does **not** yet demonstrate a better financial outcome than the simplest substitute, and its public judge bundle is not the same artifact as the live system. On the evidence available to an independent judge on 2026-12-01, **12/20** is the fair score: 3 for Execution, 4 for Integration, 2 for Usefulness, and 3 for Craft.
