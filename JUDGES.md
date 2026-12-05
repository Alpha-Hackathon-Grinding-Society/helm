# For judges: ten minutes, every claim checkable

Helm is a stablecoin vault on Base Sepolia whose allocation is proposed by a model and
**decided by a Reactive contract on Lasna**. The model asks for a liquidity position; the
contract clamps it to the owner's envelope, vetoes it when the measured fee edge does not
beat lending, and exits on its own when volatility spikes. The model is an input, not a
dependency.

The claim to check is not "an AI trades". It is: **the contract overrode the model on
chain, and the override is in the events.**

## Five links

| What | Where |
| --- | --- |
| Live dashboard | <https://helmtheta.vercel.app> |
| Machine-readable proof | <https://helmtheta.vercel.app/proof.json> |
| On-chain evidence, every cycle | [`docs/EVIDENCE.md`](docs/EVIDENCE.md) |
| Every number, and what it is read from | [`docs/CLAIMS.md`](docs/CLAIMS.md) |
| Demo video (under three minutes) | [`docs/helm-demo.mp4`](docs/helm-demo.mp4) |

The repository is <https://github.com/Alpha-Hackathon-Grinding-Society/helm>.

## One command

From a fresh clone, set up once (Foundry 1.9.0, uv, Node 24; details in the README's
"Run it from a fresh clone"):

```bash
(cd contracts && forge build) && (cd agent && uv sync --extra dev) && (cd dashboard && npm ci)
```

Then:

```bash
bash scripts/verify-deployment.sh
```

If the setup is incomplete, it stops before checking anything, names what is missing and
exits 2.

It reads the deployment record, then re-checks the live deployment from the two chains:
bytecode, wiring, limits, the enforcer's mirror, the reserve, and one decisive receipt for
every full cycle. It exits non-zero if any check fails. Nothing is taken from the
docs; the docs are what it checks against.

The test suites are three commands:

```bash
cd contracts && forge test          # 56 tests
cd agent && .venv/bin/python -m pytest tests   # 185 tests
cd dashboard && npm test                        # 70 tests
```

## The ten-minute path

1. **Open the dashboard** and read the cycle table. Each row is one cycle: what the model
   asked for, what the contract allowed, and the transaction that proves it.
2. **Find cycle 7.** The model asked for 9,669 bps of the vault in liquidity. The contract's
   ceiling was 4,000. The row shows the clamp and links
   [`ProposalClamped` on Lasna](https://lasna.reactscan.net/tx/0x0ed24a17a6f20cecf751913755d6aa5b9f0cb0a37c3fb66c3c86f7aaa625cd5f)
   and the [rebalance on Base](https://sepolia.basescan.org/tx/0xca0880155d019e507a8839536fa67535c0541db91cfab603b71a787a3b46d0ff).
3. **Find cycle 307.** The model asked for 9,304 bps. The fee APR the contract had measured
   itself was 33 bps against a 300 bps lending rate, so it vetoed to zero
   ([`ProposalClamped`, mask 33](https://lasna.reactscan.net/tx/0x2c5ce4114a8b8978b19ac441ee58b6fdeda9f982d7e379eee6949ad6d8504d31)).
   That is an on-chain decision the model did not make. (Cycles 1–6 were also vetoed, but
   before the contract had measured any fee edge; an unmeasured edge counts as none.)
4. **Find cycle 8.** The price shock is live; the contract opened no proposal window and
   pulled the vault out on its own (`AutonomousExit`).
5. **Follow the replay, cycles 412 → 419.** Sixteen real Base mainnet ETH/USDC bars were
   replayed into the mock pool (`history_replay-1`, labelled as scripted everywhere). When
   the real fees arrived, cycle 412 let the model in at the 40% ceiling and the vault moved
   ([Lasna](https://lasna.reactscan.net/tx/0x21dd996138b8c19b88a1a0e31413f9fbecdbe76e8a25f84b47b1df87c88341fe),
   [Base](https://sepolia.basescan.org/tx/0xd6b3d562c00889ec0500c030cf55ea8e906e659f45cad17faca220e725682781)); when the
   measured edge decayed, cycle 419 vetoed and moved it back to 0%
   ([Lasna](https://lasna.reactscan.net/tx/0x598c28d60443c9a84f1215b891b598d8d51348c106f88794bdd0ccb050c257cd),
   [Base](https://sepolia.basescan.org/tx/0x3e7b665708d5342a057cff21c2796555cc4b639a2743a403fd59a9786576fc3d)).
6. **Open `/try` and set your own limits.** It runs them through the deployed enforcer's
   bytecode, fetched from Lasna, in an in-process EVM, and shows the contract's own events
   next to the real cycle where the same rule fired. Read-only: nothing is sent.
7. **Open `/proof.json`.** The `integration` block lists every subscription with its topic
   hash and emitter, the callback authorization rules, and a per-cycle join: origin,
   proposal, evaluation, callback, confirmation. `allJoinsComplete` is computed from the
   committed chain record, not asserted.
8. **Open `docs/EVIDENCE.md`.** Every cycle, every hash, and the operator-made moves
   labelled as scripted. The cycles that expired are listed with their causes, including
   the ones caused by this build's own bugs.
9. **Run the one command.** It should print a pass count and exit zero.

## What each criterion should be judged on

| Criterion | The evidence | Where |
| --- | --- | --- |
| **Execution** | Two chains, one `cycleId`. Every cycle Helm has opened is in the evidence table, with the full ones complete end to end and the expired ones explained. Every hash is re-readable on the explorers. The live counts are generated in `docs/CLAIMS.md`. | `docs/EVIDENCE.md`, `/proof.json`, `scripts/verify-deployment.sh` |
| **Integration** | The enforcer is not a forwarder. It holds the limits, judges each proposal, vetoes on a fee edge it measured itself, exits on volatility, and only mirrors a position after the vault confirms it (`PositionSynced`). Nine subscriptions, listed with topic hashes. The measured veto fired 104 times on chain (`docs/VETOES.md`). The first eight: cycles 307 and 308 emitted `ProposalClamped` with the `ECONOMIC_VETO` bit after 22 fee samples measured 33 and 12 bps against 300 bps of lending, and every cycle from 317 to 322 measured 1 bps; volatility was 412 bps — under the exit. | `contracts/src/HelmReactive.sol`, `/proof.json` → `integration`, `docs/CLAIMS.md` |
| **Usefulness** | "Best rate now" is wrong an hour later. The backtest compares Helm with the best-rate baseline on 23.5 days of real Base mainnet swaps: Helm −4.96%, best rate now −25.66%. Helm loses to all-lending by 5.15 points and that is published too. | `README.md` §Backtest, `docs/BENCHMARK.md`, `agent/models/metrics.json` |
| **Craft** | 56 Foundry, 185 Python, 70 dashboard tests; a one-command reproduction of the backtest; a generated claims registry; a live dashboard that reads the chain; a demo under three minutes. | the three commands above, `scripts/reproduce-backtest.sh` |

## What it costs to run

Measured, not estimated. The reserve and balance move as the loop runs; these are the
readings on 2026-11-30 and the live values are `reserveCallsRemaining()` and
`cast balance` on the enforcer.

| Item | Measured | Notes |
| --- | --- | --- |
| lREACT per `react()` call | 0.0125 lREACT | 0.013 is budgeted in the contract, so the runway is never optimistic |
| Calls per cycle | 2 if the proposal is a no-trade, 4–5 if it executes | cron tick + proposal, then position sync, swap and rate updates |
| Reserve | 561 budgeted calls | read from `reserveCallsRemaining()` on 2026-12-02 |
| Runway at the 1,000-block cadence | 2–5 days | 3.5 cycles/h; the low end assumes every cycle executes |
| Base Sepolia gas, rebalance | 429,526 gas ≈ 0.0000026 ETH | at the 0.006 gwei measured on cycle 7 |
| Base Sepolia gas, autonomous exit | 258,096 gas ≈ 0.0000015 ETH | cycle 8 |
| Callback gas limit | 2,000,000 | four times the measured rebalance, because 400,000 was too tight |

The reserve is the binding constraint, not gas. The contract does not slow itself down:
the operator keeps it alive by funding it (`fund()`, open to anyone, via
`scripts/topup-lreact.sh`) or, as the owner, by moving it to the 10,000-block cron topic
with `setCronTopic`, which trades cycle frequency for weeks of runway. The gate fails if the
reserve is low or the contract owes the network anything.

## What is real, and what the operator made

A testnet has no organic market. Twenty-seven moves were made by the operator on purpose:
two 25,000 USD market-maker swaps and 22 labelled 10 USD swaps that give the mock pool
flow (and, on 1 December, brought the measured volatility under the exit so the economic
veto could be reached on the fee edge), one stale proposal that demonstrates the refusal
guard, one price shock that triggers the autonomous exit, and one replay of 16 real Base
mainnet bars, time-compressed, that the contract moved funds in and out on. They are listed in
`deployments/scenarios.json`, labelled in the dashboard, and named in
`docs/EVIDENCE.md`. The contract's reactions to them are real transactions on real chains.
None of the twenty-seven is a return, and none is counted as one.

## Limits this entry does not hide

- **The mock pools are mocks.** The lending and LP venues on Base Sepolia are contracts
  written for this build. The price history the model trains on is real Base mainnet
  Uniswap v3 data; the execution venue is not.
- **The agent runs on a personal laptop, and it missed cycles.** It runs on a Windows laptop
  under WSL; a host restart pauses it until someone logs in. 375 cycles were written off
  unanswered, each in a window with its cause in `deployments/outages.json`: 222 host gap
  (agent suspended: the laptop slept with its lid closed, the VM ran out of memory or was
  stopped), 142 agent error (this build's own bugs, fixed in `8565eb5` and `1fe58fd`, and DNS
  or RPC failures), 7 agent chose not to act (the stale-history guard), 4 undiagnosed. The host
  causes were fixed at 20:37 UTC on 4 December; cycle 537 is the first cycle after the fix.
  The agent answered 174 of 549 cycles over the whole run (32%); 14 of 14 since the host fix at cycle 537 (100%) in the committed ledger snapshot (cycles 1–550, taken 00:46 UTC on 5 December 2026;
  `docs/UPTIME.md`); the live figure is on the dashboard's banner and from `scripts/uptime.py`. The expiry is the designed failure mode:
  the contract writes the cycle off and stays safe. A production deployment would run the
  agent on a hosted VM.
- **Forecast skill: comparable to simple baselines on 139 live forecasts; the difference is not statistically significant.**
  The contract grades every forecast on chain (`ForecastGraded`), but its running error compares an annualised
  forecast for the real pool with a per-step measure on the scripted pool, so the skill measure is the off-chain
  re-grade (`docs/FORECAST-GRADING.md`) tested in `docs/FORECAST-SIGNIFICANCE.md` (Diebold-Mariano p 0.09–0.32).
- **The contract's veto cost 0.86 points** on the backtest window. It cut average LP
  exposure from 37.6% to 17.0% and doubled the trade count. The safety rule is not free and
  the number is published rather than buried.
- **Helm loses to all-lending** by 5.15 points over the window. It beats the best-rate
  baseline by 20.70 points. Both are in the same table.
- **The contracts are not audited.** They are a testnet artefact holding mock assets. Do
  not put real money in them.
