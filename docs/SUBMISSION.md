# Helm — DoraHacks submission text

## Still to fill

- [ ] **Repository revision submitted** — this is filled at submission time from the submitted public Git commit.
- [ ] **Builder profile URL** — the owner still has to supply the DoraHacks builder profile URL.

The fields below are the text to paste into the submission form.
The two fields marked below must not be submitted in that state.

## Form checklist (DoraHacks, Reactive Omni Buildathon)

One track per build; repository link and video link are both enforced by the form.
Answers to the additional questions cannot be edited after the first submit.

| Field | Value | Source |
| --- | --- | --- |
| Track | **Reactive Meets AI** | the model's proposal is what the reactive contract judges every cycle |
| Repository (public) | https://github.com/Alpha-Hackathon-Grinding-Society/helm | `git remote -v` |
| Revision | the public `main` commit at submission time | `git rev-parse HEAD` after the last push |
| Demo video (< 3 min) | https://helmtheta.vercel.app/helm-demo.mp4 | served by the dashboard deployment; hash in "Demo video URL" below |
| Live app | https://helmtheta.vercel.app | unauthenticated `curl` returns 200 |
| Machine-readable proof | https://helmtheta.vercel.app/proof.json | same deployment |
| Builder profile URL | owner to supply | DoraHacks account |
| Q1 contract addresses | answer below | `deployments/base-sepolia.json`, checked by `scripts/verify-deployment.sh` |
| Q2 full-loop tx hashes | answer below | `agent/ledger/chain-events.jsonl`, receipts re-read by the gate |
| Q3 latency (Every Second Counts only) | leave blank: Helm is not entered in that track | — |
| Q4–Q6 | answers below; Q4 and Q6 are the owner's to confirm | — |

## Additional question answers (paste-ready)

### Q1. Deployed contract addresses, and which network (Reactive mainnet or Lasna)?

Reactive Lasna testnet (chain ID 5318007): HelmReactive, the enforcer, at 0xcc7F393dB71703D3E1124863fC57C9445F0De211 (https://lasna.reactscan.net/address/0xcc7F393dB71703D3E1124863fC57C9445F0De211). It subscribes to a Lasna cron topic and to eight event types on Base Sepolia (pool swaps and fee tier, the lending rate, and the vault's proposal, limits, pause, agent and position events).

Base Sepolia (chain ID 84532), the destination: HelmVault 0x4211cCccaC705Cb185B19669D626Fd2f93122E98; mock USD token 0x741C2e0bF2C2B995e30Fe0DC9bDa95894a1922A4; mock ETH/USD liquidity pool 0x18191E5e0Ec17F02cAb661B988Ca18B87423A832; mock lending pool 0x7567278Bdd40d967991e02464409407c1E8E2caf. The vault accepts callbacks only through the Reactive callback proxy 0x476F44b11F5C942c58f4c8E3d0300E5710743585 with the enforcer's address injected.

No mainnet deployment. `bash scripts/verify-deployment.sh` re-checks every address, the wiring and the deployed bytecode against the committed build.

### Q2. Transaction hashes showing the full loop, from origin event to callback.

Cycle 7, the full loop ending in funds moving (model asked 9,669 bps of liquidity, the contract allowed the user's 4,000 bps maximum):
1. Lasna cron → enforcer opens the cycle: 0xf8548d12fa49e91c15056bac9ddf7d582eeab736246379e4fca2f02ee7376f68
2. Callback to Base Sepolia, vault asks the agent (DecisionRequested): 0x0fc56e632164a1d7941c179e3d33d4ed16e07037a29cee4b0aebb60b62d4481c
3. Origin event on Base Sepolia, the model's proposal (ProposalPosted): 0xd86e97d01c716e33d2f193779cc7e2324f659f3fae81f40448aba21a0e5a468c
4. Reactive transaction on Lasna, the enforcer judges and clamps it (ProposalClamped 9669 → 4000): 0x0ed24a17a6f20cecf751913755d6aa5b9f0cb0a37c3fb66c3c86f7aaa625cd5f
5. Callback on Base Sepolia, the vault moves the funds (Rebalanced): 0xca0880155d019e507a8839536fa67535c0541db91cfab603b71a787a3b46d0ff

The contract also acts without the model. Autonomous exit after a labelled scripted 18,000 bps shock: Lasna 0x4111d6ae5548e17a4198c4df4a4f339f8c46053d1cfd53f799f36a22df3b4385 → Base 0x8256bc064ca65f6adc98dcdae544e18b611772cba42ec72cac8de81f1f9d24e9.

A refusal: cycle 19's proposal arrived after the 600 s freshness window, refused as STALE on Lasna: 0x742e4e01c922d498e4a8cc9a774583f4a9a5cb5b5b86c4444e273f8db9033fe2.

A measured economic veto: cycle 307, fee APR measured on chain at 33 bps against 300 bps lending, 9,304 bps clamped to zero: 0x2c5ce4114a8b8978b19ac441ee58b6fdeda9f982d7e379eee6949ad6d8504d31.

The same full loop on replayed real history (labelled scenario history_replay-1: 16 real Base mainnet ETH/USDC bars from 8 Nov 2026, time-compressed into the mock pool by the operator). Cycle 412, into liquidity when the real fees arrived (model asked 9,118 bps, the contract allowed 4,000):
1. Lasna cron → enforcer opens the cycle: 0xc81ecdff1b1217cd042ccd622fb9aed136719d5625bd47c77e7fb1899441c123
2. Callback to Base Sepolia, vault asks the agent: 0x2920ce50f97bfd4a308c3a94f7fb425da058b01d8367c45c272d15018762693e
3. Origin event, the model's proposal: 0x44c2f6f1df53a1a0f5e6ce7a6ddc5c6a341e3cbb38de289e25b458dd8b3e292e
4. Lasna, the enforcer measures the fee edge and clamps to the cap: 0x21dd996138b8c19b88a1a0e31413f9fbecdbe76e8a25f84b47b1df87c88341fe
5. Base Sepolia, the vault moves into liquidity: 0xd6b3d562c00889ec0500c030cf55ea8e906e659f45cad17faca220e725682781
Cycle 419, back out once the measured edge decayed (model asked 6,946 bps, the contract vetoed to 0): Lasna 0x598c28d60443c9a84f1215b891b598d8d51348c106f88794bdd0ccb050c257cd → Base 0x3e7b665708d5342a057cff21c2796555cc4b639a2743a403fd59a9786576fc3d.

Every hash for every cycle is in docs/EVIDENCE.md, and the gate re-reads one decisive receipt per full cycle.

### Q3. For Every Second Counts: what full-loop latency did you measure, and how?

Leave blank (Helm is entered in Reactive Meets AI).

### Q4. Was this your first time building with Reactive? Your first smart contract?

Owner to confirm before pasting. Draft: "First time building with Reactive. Not my first smart contract."

### Q5. What was the hardest part of building with Reactive?

Treating lREACT as fuel rather than a balance. The network charges each react() call after it runs, so a reactive contract can run dry or fall into debt, and then it simply stops being called: no revert, no error, just a loop that goes quiet. It was the most surprising operational fact in the build, so the enforcer settles its debt before handling any log, keeps a reserve floor, exposes how many calls it has left, and the deployment gate fails if the reserve is low or the contract owes the network anything. The second hard part was making a cross-chain loop honest about time: the proposal and the verdict live on two chains with clocks about a second apart, a cycle can be answered late, and an off-chain agent can miss a cycle entirely. So the enforcer checks freshness and cycle identity itself, refuses stale or mismatched proposals, and stays safe with no agent at all; when the agent was down for a week on v1, the contract kept opening cycles and moved nothing.

### Q6. How did you hear about the buildathon?

Owner to answer.

## Project name

Helm

## One-line claim (vision)

Helm lets an AI manage a stablecoin split without letting it break your limits: a neural network proposes how much goes into liquidity every cycle, and a Reactive contract checks each proposal on-chain, clamping, refusing or vetoing it before any funds move.

## Description

### Short description

Stablecoin funds have to be split between lending and liquidity provision, and today's best rate can be wrong by the next hour.
Helm uses an off-chain neural network to propose the split, then puts the proposal through a reactive contract that applies the user's limits before any funds move.
The enforcer runs on Reactive Lasna and reaches a vault on Base Sepolia through Reactive callbacks.
The evidence is live: the generated chain record for the current deployment contains 550 cycles opened on chain, 160 of them complete cycles, 169 proposals clamped by the contract, 6 proposals refused, 4 rebalances that moved test funds and 1 autonomous exit with no model proposal.
375 cycles were written off unanswered, each labelled by cause in deployments/outages.json: 222 host gap (agent suspended), 142 agent error, 7 agent chose not to act, 4 undiagnosed. The agent runs on a personal Windows laptop under WSL, and a host restart pauses it until someone logs in. The host causes were fixed at 20:37 UTC on 4 December (cycle 537 is the first cycle after the fix); the agent answered 174 of 549 cycles over the whole run (32%); 14 of 14 since the host fix at cycle 537 (100%) in the committed ledger snapshot (cycles 1–550, taken 00:46 UTC on 5 December 2026); the live figure is on the dashboard's banner and from scripts/uptime.py.
The contract's economic veto is exercised on both paths: 104 of 97 vetoes on a measured edge, the rest (cycles 1–6 and 411) before the contract had measured any fee edge; docs/VETOES.md reads `feeEdgeMeasured()`, the fee APR and the edge at the block before every verdict.
On a labelled replay of 16 real Base mainnet bars, the contract let the model into liquidity when the measured edge cleared lending (cycle 412, clamped to the 40% cap, funds moved) and pulled the vault back out when it decayed (cycle 419, vetoed, funds moved).
Anyone can put their own limits to the deployed enforcer at /try: it runs the contract's bytecode, fetched from Lasna, in an in-process EVM and shows the contract's own events. Read-only: no transaction is sent.
The backtest is also reported against simple alternatives, including the cases where Helm loses.

### Long description

#### The problem

A stablecoin fund cannot earn by choosing today's highest advertised rate and leaving the decision there.
Rates and volatility change, and the right share in a liquidity position depends on both the expected fee yield and the risk of the market moving.
Helm treats this as a recurring allocation problem rather than a one-off rate comparison.

The model is allowed to make a proposal.
It is not allowed to decide what happens.
The user's approved risk envelope is the authority, and the reactive contract applies it on-chain.

#### How it works

Helm has three parts.

- A NumPy multilayer perceptron runs off-chain and proposes the share of the vault that should sit in a liquidity position.
- `HelmReactive` on Reactive Lasna opens a cycle, receives the proposal event, checks it against the approved envelope and requests the permitted allocation.
- `HelmVault` on Base Sepolia holds the test funds and approved limits, and moves the position only when the pinned enforcer or Reactive callback proxy asks it to.

The allocation model is trained on real market history rather than synthetic examples.
The generated claims registry records 7822 training-history bars of 900 s, 7530 labelled dataset rows and 2259 held-out evaluation rows.
The history covers the Uniswap v3 ETH/USDC pool on Base mainnet at `0xd0b53D9277642d899DF5C87A3966A349A798F224`, whose pool fee is 5 bps.
The training run uses 400 epochs, a $100,000.00 capital base, a 300.0 bps lending rate and a 5.0 bps rebalance cost per trade.
The history is pinned in git so the run can be reproduced exactly: `bash scripts/reproduce-backtest.sh` extracts the snapshot, checks its sha256, re-runs the training and compares the fresh metrics with the committed ones field by field.

On each cycle, the enforcer on Reactive Lasna opens a decision and calls the vault on Base Sepolia.
The agent listens for the vault's request, runs the model and posts a proposal on Base Sepolia.
The Reactive network carries that proposal event back to the enforcer on Reactive Lasna.
The enforcer clamps or refuses it, then requests the allowed action from the vault on Base Sepolia.
The vault records the resulting position and the cycle is complete.

Anthropic's language model is used only to write the plain-English explanation of a cycle.
It receives the facts already decided by the model and contract and never chooses an allocation amount.
If that paid explanation service is unavailable, Helm still answers the cycle with a deterministic explanation.
In the committed evidence snapshot, 52 of 174 answered cycles had an explanation from the language model; the rest used the deterministic template, because the paid endpoint's weekly allowance ran out after cycle 195 and was raised again on 3 December. Each cycle card on the dashboard says which source wrote it.

The enforcer also grades every forecast on chain (`ForecastGraded`; 141 forecasts graded on chain in the committed snapshot).
That on-chain running error compares an annualised forecast for the real Base mainnet pool with a per-step measure on the scripted Base Sepolia pool, so it is not a skill measure.
`scripts/grade-forecasts.py` re-grades the 139 cycles on the forecast's own scale, against the next hour of the real pool, beside two baselines (mean absolute error, basis points):

| Forecast | Model | Last value | EWMA (λ 0.94) |
| --- | --- | --- | --- |
| Next-hour volatility, annualised | 5993.0 | 7538.5 | 7546.3 |
| Next-hour fee yield, annualised | 2112.3 | 2645.7 | 2957.6 |

Forecast skill: comparable to simple baselines on 139 live forecasts; the difference is not statistically significant (block-bootstrap 95% intervals cross zero; Diebold-Mariano p from 0.09 to 0.32; `docs/FORECAST-SIGNIFICANCE.md`). The absolute errors are large because one hour is a noisy target for every forecaster.

#### The Reactive integration

The Reactive contract is on Reactive Lasna, chain ID 5318007, at `0xcc7F393dB71703D3E1124863fC57C9445F0De211`.
The vault, token and both market mocks are on Base Sepolia, chain ID 84532.
The vault is at `0x4211cCccaC705Cb185B19669D626Fd2f93122E98`.

The enforcer on Reactive Lasna subscribes to the mock market events on Base Sepolia and to the vault's proposal, limits, pause and agent events.
It uses those cross-chain events to open cycles, mirror the user's envelope, judge proposals and issue the next instruction.
The Base Sepolia callback proxy at `0x476F44b11F5C942c58f4c8E3d0300E5710743585` injects the calling enforcer's address, and the vault checks that pinned sender before it acts.

The reactive contract is the safety layer rather than a pass-through.
It applies the user's limits, rejects stale, foreign, replayed and mismatched proposals, skips a move below the minimum trade and can veto a liquidity position when its on-chain fee measurement does not beat lending.
It can also act without the model: if observed volatility breaches the approved exit level, the only autonomous move it may make is to force the LP share to zero.

#### The on-chain proof

`scripts/collect-evidence.py` reads the two chains and writes `docs/EVIDENCE.md` and `agent/ledger/chain-events.jsonl` from the same pass.
The generated record for the current deployment contains 550 cycles opened on Reactive Lasna, of which 160 are complete cycles.
It contains 169 proposals clamped by the contract, 111 proposals stopped by the economic veto (104 of 97 vetoes on a measured edge; docs/VETOES.md) and 6 proposals refused before execution.
There are 4 rebalances that moved test funds, of which 2 opened a liquidity position (cycle 7, and cycle 412 on the labelled history replay, which cycle 419 then closed), and 1 autonomous exit with no model proposal.
375 cycles were written off unanswered. Each sits in a window classified in `deployments/outages.json` and rendered in `docs/EVIDENCE.md`: 222 host gap (agent suspended; the laptop slept with its lid closed on 30 November–1 December and 2–4 December, two film renders ran the VM out of memory on 4 December, a host restart, a supervisor killed with its terminal), 142 agent error (this build's history-sync bug, fixed in `8565eb5`, and restart walk-back, fixed in `1fe58fd`; DNS and Base Sepolia RPC failures; one reconciliation delay), 7 agent chose not to act (the stale-history guard) and 4 undiagnosed. The host causes were fixed at 20:37 UTC on 4 December; cycle 537 is the first cycle after the fix, and the agent answered 174 of 549 cycles over the whole run (32%); 14 of 14 since the host fix at cycle 537 (100%) (`docs/UPTIME.md`).
The median open-to-proposal latency is 51 s and the median open-to-enforced latency is 50 s; the worst observed enforcement took 516 s.

The measured economic veto fired 104 times (docs/VETOES.md lists every one with the enforcer's own readings), on fee samples from operator-made swaps. The first eight show the mechanism. At the Lasna block immediately before each of them, the enforcer reported `feeEdgeMeasured() == true`, 22 fee samples and 412 bps of volatility, below the 1,200 bps exit. Cycle 307 measured a fee APR of 33 bps against 300 bps of lending and clamped 9,304 bps to zero with mask 33 (`LP_ABOVE_MAX | ECONOMIC_VETO`) in block 9,731,036, transaction `0x2c5ce4114a8b8978b19ac441ee58b6fdeda9f982d7e379eee6949ad6d8504d31`. Cycle 308 measured 12 bps and clamped 9,302 bps to zero in block 9,732,040, transaction `0x3f8bf936951a07976ce56c4ca60d1a44fe8f085c51f3ee73f51d9cc7a4c4f031`. Cycle 317 measured 1 bps and vetoed 3,451 bps to zero with mask 32 in block 9,741,367, transaction `0x5083ae1beafa115593c946aca7c2eb635811d8e9f312f7337efc69b2b15046a6`. Cycles 318–322 repeated the 1 bps veto at blocks 9,742,075 / 9,743,024 / 9,744,361 / 9,745,026 / 9,746,051, with model LP shares of 7,145 / 4,950 / 7,961 / 3,347 / 2,685 bps all clamped to zero; the five transaction hashes are in the measured-veto table in `README.md` and in `docs/EVIDENCE.md`. No funds moved in any of the eight. The 22 fee samples came from 22 labelled 10 USD market-maker swaps, scripted to give the mock pool flow and to lower the measured volatility so the veto is reached on the fee edge rather than on volatility.

The previous deployment is kept as history, labelled v1 everywhere and never used as v2 performance.
(v1) It ran on a faster cron cadence and recorded 807 cycles opened on chain, 171 of them full cycles, 170 proposals clamped and 4 rebalances that moved test funds.
(v1) 634 of those cycles were written off unanswered, and the longest run was 586 consecutive cycles (182–767, 17–24 Nov 2026) — the week the agent process was down.
During that week the enforcer kept opening cycles and closed each one with no proposal and no funds moved: the contract stayed safe without the AI, which is the point of the design.

The generated claims registry records 56 passing Foundry tests, 185 passing Python tests and 70 passing dashboard tests.
The live deployment verifier is `bash scripts/verify-deployment.sh`; it checks the addresses, wiring, envelope, deployed bytecode, callback funding, Reactive reserve and evidence record, re-reads a decisive receipt for every full cycle from the chain, and exits non-zero if any check fails.

#### The backtest, including where Helm loses

The evaluation is out of sample on the held-out rows of real Base mainnet history.
The comparison uses the same capital, lending rate and rebalance cost for each strategy.

| Strategy | Total return | Max drawdown | Trades | Fees earned | Rebalance cost |
| --- | --- | --- | --- | --- | --- |
| Helm (model + contract rules) | -4.96% | -6.63% | 226 | $109 | $3,793 |
| Helm (model alone) | -4.10% | -7.15% | 111 | $140 | $1,029 |
| Best rate now | -25.66% | -25.70% | 438 | $275 | $18,863 |
| Static 50/50 | -6.68% | -8.42% | 0 | $181 | $0 |
| All lending | +0.19% | 0.00% | 0 | $0 | $0 |
| All LP | -13.56% | -16.91% | 0 | $363 | $0 |

Helm beats the best-rate-now strategy by 20.70 percentage points of total return on this
window, and it does so in each of the four consecutive disjoint windows the evaluation
region was split into.
That is not the whole result.
Helm loses to all lending by 5.15 points.
Helm's 226 trades cost $3,793 in rebalance cost, which is more than twice the 1.72 points
it wins against static 50/50: the allocation itself earned that cost back before the net
margin was left over.
The evaluated window is a falling market, so remaining in lending is the safer result on
these rows.
The contract's own economic veto, applied on top of the model's proposals, cost 0.86
points here: the model alone returned -4.10%, and the same model with the veto returned -4.96%.
It halved the liquidity exposure and saved the impermanent loss that came with it, but it
doubled the number of trades and paid $2,764 more in rebalancing, and the whipsaw cost more
than the exposure it avoided. The rule is deployed and firing on chain; on this history, with
this cost model, it is not free.
The submission therefore makes no claim that the model beats every simple alternative or
that it demonstrates savings.

#### Safety

The deployed user envelope allows an LP share from 0 to 4000 bps and a range width from 500 to 4000 bps.
It applies a 20 s cooldown, a 1200 bps volatility exit level, a 1000 bps minimum trade and a 600 s freshness window.
The vault stores that envelope and the enforcer mirrors it from the vault's `LimitsUpdated` event.

The vault pins both the Reactive callback proxy and the enforcer as its only permitted callback senders.
The agent key can post a proposal and nothing else.
The model proposal carries no authority to move funds, and the vault refuses to spend the same cycle twice.
Every clamp, refusal, no-trade, rebalance and autonomous exit is emitted as an on-chain event.

## Tech stack

- **Contracts:** Solidity, Foundry, the Reactive Omni library and OpenZeppelin contracts.
- **Reactive layer:** `HelmReactive` on Reactive Lasna (chain ID 5318007), with cross-chain callbacks to Base Sepolia (chain ID 84532).
- **Destination layer:** `HelmVault`, a mock ERC-20, a mock lending pool and a mock ETH/USDC pool on Base Sepolia.
- **Model and agent:** Python, a NumPy MLP for allocation, Ethereum signing and chain clients, with pytest coverage.
- **Dashboard:** Next.js, React, TypeScript and viem for reading the live chain state.
- **Explanation layer:** Anthropic through the Kite Passport paid endpoint; it writes explanations only.
- **Evidence:** Foundry and `cast` for contract checks, plus `scripts/collect-evidence.py` for the generated on-chain record.

## Repository URL

https://github.com/Alpha-Hackathon-Grinding-Society/helm

## Repository revision submitted

Filled at submission time from the submitted public Git commit.

## Live app URL

https://helmtheta.vercel.app

## Contract addresses

| Contract | Network | Chain ID | Address | Explorer |
| --- | --- | --- | --- | --- |
| Reactive enforcer (`HelmReactive`) | Reactive Lasna | 5318007 | `0xcc7F393dB71703D3E1124863fC57C9445F0De211` | [Reactscan](https://lasna.reactscan.net/address/0xcc7F393dB71703D3E1124863fC57C9445F0De211) |
| Vault (`HelmVault`) | Base Sepolia | 84532 | `0x4211cCccaC705Cb185B19669D626Fd2f93122E98` | [BaseScan](https://sepolia.basescan.org/address/0x4211cCccaC705Cb185B19669D626Fd2f93122E98) |
| Mock USD token | Base Sepolia | 84532 | `0x741C2e0bF2C2B995e30Fe0DC9bDa95894a1922A4` | [BaseScan](https://sepolia.basescan.org/address/0x741C2e0bF2C2B995e30Fe0DC9bDa95894a1922A4) |
| Mock LP pool | Base Sepolia | 84532 | `0x18191E5e0Ec17F02cAb661B988Ca18B87423A832` | [BaseScan](https://sepolia.basescan.org/address/0x18191E5e0Ec17F02cAb661B988Ca18B87423A832) |
| Mock lending pool | Base Sepolia | 84532 | `0x7567278Bdd40d967991e02464409407c1E8E2caf` | [BaseScan](https://sepolia.basescan.org/address/0x7567278Bdd40d967991e02464409407c1E8E2caf) |
| Reactive callback proxy | Base Sepolia | 84532 | `0x476F44b11F5C942c58f4c8E3d0300E5710743585` | [BaseScan](https://sepolia.basescan.org/address/0x476F44b11F5C942c58f4c8E3d0300E5710743585) |

## Example transaction hash

Cycle 7 on Base Sepolia moved test funds into a liquidity position after the Reactive
enforcer had clamped the model's 9669 bps proposal down to the user's 4000 bps maximum.
The vault requested 4000 bps and the mock pool booked 3999 bps after integer rounding.

`0xca0880155d019e507a8839536fa67535c0541db91cfab603b71a787a3b46d0ff`

[Open the transaction on BaseScan](https://sepolia.basescan.org/tx/0xca0880155d019e507a8839536fa67535c0541db91cfab603b71a787a3b46d0ff)

## Explorer link

- Reactive Lasna explorer: https://lasna.reactscan.net/
- Base Sepolia explorer: https://sepolia.basescan.org/
- Cycle 7 judgement on Reactive Lasna: [`0x0ed24a17a6f20cecf751913755d6aa5b9f0cb0a37c3fb66c3c86f7aaa625cd5f`](https://lasna.reactscan.net/tx/0x0ed24a17a6f20cecf751913755d6aa5b9f0cb0a37c3fb66c3c86f7aaa625cd5f)
- Cycle 7 fund movement on Base Sepolia: [`0xca0880155d019e507a8839536fa67535c0541db91cfab603b71a787a3b46d0ff`](https://sepolia.basescan.org/tx/0xca0880155d019e507a8839536fa67535c0541db91cfab603b71a787a3b46d0ff)

## Demo video URL

https://helmtheta.vercel.app/helm-demo.mp4

The video is 128.28 seconds (2 min 08 s), silent, 1280×720 H.264, sha256
`88ea643b4750e043496d0a4847814c2f4843788da58e1229ad48d448fd7ccc64`. It is a screen
recording of the live dashboard, the Lasna transaction that clamped Cycle 7 (including the
`ProposalClamped` log's topic0 and the confirmed Base Sepolia callback), the Lasna
transaction that refused Cycle 19 as `STALE`, and the same two cycles in the dashboard
with their plain-English explanations. The committed file is `docs/helm-demo.mp4` and the
recorder that made it is `scripts/demo-video.mjs`.

## Builder profile URL

TO BE FILLED AT SUBMISSION

## Required tool or platform project URL

Reactive developer documentation: https://dev.reactive.network/

## Disclosures (funding, prior work, team)

- Helm was built during the Reactive Omni Buildathon.
- Helm has received no sponsor funding.
- The mock lending pool and mock LP pool are Helm's own test contracts.
- The allocation model is a NumPy multilayer perceptron (forward and backward pass written by hand, no deep-learning framework).
- The LLM is Anthropic, accessed through Kite Passport.
- The LLM only writes explanations; it never chooses an allocation amount.
- The Reactive Omni library is a dependency, while the submitted contracts, agent, model pipeline, dashboard and evidence tools are the Helm submission.

## Other: transaction hashes showing the full loop

These are the transactions for complete cycle 7, which ended in a rebalance that moved test funds.
The rows are generated from `agent/ledger/chain-events.jsonl`, written by `scripts/collect-evidence.py` from the chain events themselves.

| Leg | Network | Transaction hash |
| --- | --- | --- |
| Cycle opened | Reactive Lasna | [`0xf8548d12fa49e91c15056bac9ddf7d582eeab736246379e4fca2f02ee7376f68`](https://lasna.reactscan.net/tx/0xf8548d12fa49e91c15056bac9ddf7d582eeab736246379e4fca2f02ee7376f68) |
| Vault asked | Base Sepolia | [`0x0fc56e632164a1d7941c179e3d33d4ed16e07037a29cee4b0aebb60b62d4481c`](https://sepolia.basescan.org/tx/0x0fc56e632164a1d7941c179e3d33d4ed16e07037a29cee4b0aebb60b62d4481c) |
| Agent proposal | Base Sepolia | [`0xd86e97d01c716e33d2f193779cc7e2324f659f3fae81f40448aba21a0e5a468c`](https://sepolia.basescan.org/tx/0xd86e97d01c716e33d2f193779cc7e2324f659f3fae81f40448aba21a0e5a468c) |
| Proposal judged | Reactive Lasna | [`0x0ed24a17a6f20cecf751913755d6aa5b9f0cb0a37c3fb66c3c86f7aaa625cd5f`](https://lasna.reactscan.net/tx/0x0ed24a17a6f20cecf751913755d6aa5b9f0cb0a37c3fb66c3c86f7aaa625cd5f) |
| Funds moved | Base Sepolia | [`0xca0880155d019e507a8839536fa67535c0541db91cfab603b71a787a3b46d0ff`](https://sepolia.basescan.org/tx/0xca0880155d019e507a8839536fa67535c0541db91cfab603b71a787a3b46d0ff) |

The proposal in that cycle asked for 9669 bps of liquidity; the contract allowed 4000 bps,
the user's maximum, and the vault opened that position.

A refusal is on chain too, of the agent's own proposal: cycle 19's proposal reached the
contract 627893 ms after the cycle opened, the freshness window is 600 s, and the enforcer
refused it with `STALE` in
[`0x742e4e01c922d498e4a8cc9a774583f4a9a5cb5b5b86c4444e273f8db9033fe2`](https://lasna.reactscan.net/tx/0x742e4e01c922d498e4a8cc9a774583f4a9a5cb5b5b86c4444e273f8db9033fe2).
No funds moved. An earlier scripted test posted a second proposal for the already-spent
cycle 5; that one was refused with `CYCLE_MISMATCH` in
[`0xfd23438fdd75877a31cfb49007413aea0a6852367b5a21b5827f53640d50b711`](https://lasna.reactscan.net/tx/0xfd23438fdd75877a31cfb49007413aea0a6852367b5a21b5827f53640d50b711).

The separate autonomous-exit evidence is the enforcer transaction on Reactive Lasna [`0x4111d6ae5548e17a4198c4df4a4f339f8c46053d1cfd53f799f36a22df3b4385`](https://lasna.reactscan.net/tx/0x4111d6ae5548e17a4198c4df4a4f339f8c46053d1cfd53f799f36a22df3b4385) and the resulting vault transaction on Base Sepolia [`0x8256bc064ca65f6adc98dcdae544e18b611772cba42ec72cac8de81f1f9d24e9`](https://sepolia.basescan.org/tx/0x8256bc064ca65f6adc98dcdae544e18b611772cba42ec72cac8de81f1f9d24e9).

## What Helm does not do

- Helm is testnet only; there is no mainnet deployment.
- The lending pool and the LP position are mocks, not integrations with a real lending market or a real liquidity position.
- The mock pool has no organic traders. Its flow is operator-made: labelled market-maker swaps, a labelled price shock, and one labelled replay of 16 real Base mainnet bars (`history_replay-1`, 8 Nov 2026), time-compressed. The contract's reactions to them are real transactions; the flow is not organic and not strategy performance.
- On the evaluated window, the model loses to always lending by 5.15 points; it beats static 50/50 by 1.72 points, which is less than its own rebalance cost.
- The contract's economic veto cost 0.86 points on that window rather than saving them.
- The code is unaudited.
- This submission does not claim adoption, demand or savings.
