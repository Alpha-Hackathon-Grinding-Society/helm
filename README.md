<div align="center">

<img src="docs/brand/helm-overview.jpg" alt="Helm's live dashboard: the latest cycle's verdict gauge, with the model's ask, the owner's limits and what the contract enforced" width="760" />

# Helm

[![MIT](https://img.shields.io/badge/license-MIT-black)](LICENSE)
![tests](https://img.shields.io/badge/tests-331%20passing-2FA46A)
![networks](https://img.shields.io/badge/networks-Reactive%20Lasna%20·%20Base%20Sepolia-8a5a14)
[![live](https://img.shields.io/badge/live-dashboard-1b1512)](https://helmtheta.vercel.app)

### The model proposes. **The contract decides.**

For each cycle it answers, a neural network proposes how much of a stablecoin vault goes into liquidity. A
**Reactive contract checks each proposal on-chain** and clamps, refuses or vetoes it before any
funds move. The agent holds no funds and cannot move them; if it goes silent, the money stays
put. Running on **Reactive Lasna** and **Base Sepolia** testnets.

**[ Demo video ↗ ](https://helmtheta.vercel.app/helm-demo.mp4)** · **[ Live app ↗ ](https://helmtheta.vercel.app)** · **[ Try your own limits ↗ ](https://helmtheta.vercel.app/try)** · **[ Verify it yourself ↗ ](#verify-it-yourself-in-30-seconds)**

</div>

---

- [What Helm is](#what-helm-is)
- [Demo video](#demo-video)
- [How it works](#how-it-works)
- [Verify it yourself in 30 seconds](#verify-it-yourself-in-30-seconds)
- [Results](#results)
- [What's real vs simplified](#whats-real-vs-simplified)
- [Repository layout](#repository-layout)
- [Run it locally](#run-it-locally)
- [License](#license)

## What Helm is

Letting an AI manage money usually means trusting the agent and the server it runs on. Helm
splits a stablecoin vault between a lending position and a liquidity position and puts the
limit between the model and the money:

- **The model proposes.** A small NumPy multilayer perceptron forecasts next-hour volatility
  and fee yield from real Base mainnet ETH/USDC history and turns that into a split.
- **The contract decides.** A Reactive contract on Lasna checks every proposal against the
  envelope the owner set. It clamps a proposal that is out of range, refuses one that is stale,
  for the wrong cycle or from the wrong sender, vetoes liquidity when the fee edge it measured
  itself does not beat lending, and skips trades too small to be worth their cost.
- **The contract can act alone.** If the volatility it measures breaches the owner's exit
  level, it pulls the vault to zero liquidity without asking the model. If the agent is absent,
  the funds stay where they are and the exit rule still works.

| | |
| --- | --- |
| Reactive enforcer (Lasna testnet, chain 5318007) | [`0xcc7F393dB71703D3E1124863fC57C9445F0De211`](https://lasna.reactscan.net/address/0xcc7F393dB71703D3E1124863fC57C9445F0De211) |
| Vault (Base Sepolia, chain 84532) | [`0x4211cCccaC705Cb185B19669D626Fd2f93122E98`](https://sepolia.basescan.org/address/0x4211cCccaC705Cb185B19669D626Fd2f93122E98) |
| Agent (proposals only; holds no funds) | [`0x994E360C9bd0863Ef17Bc5Fd23e7dEa1284Da682`](https://sepolia.basescan.org/address/0x994E360C9bd0863Ef17Bc5Fd23e7dEa1284Da682) |
| Live dashboard | <https://helmtheta.vercel.app> |
| Machine-readable proof | <https://helmtheta.vercel.app/proof.json> |
| Step-by-step verification | [`VERIFY.md`](VERIFY.md) |
| First deployment (v1), kept as history | [`docs/DEPLOYMENTS.md`](docs/DEPLOYMENTS.md) |

## Demo video

On YouTube: <https://youtu.be/iD4Schnb8AQ>. The same film is served at
<https://helmtheta.vercel.app/helm-demo.mp4> (the committed file is
[`docs/helm-demo.mp4`](docs/helm-demo.mp4), sha256 `c40b8078…e52c`). A narrated 2:15 film: what
stops the agent on its worst day, one cycle across both chains, cycle 7 clamped on both explorers,
`/try`, the v1 outage, forecast grading and the backtest, and the gaps in the run.

## How it works

```
  market data            the model                 the contract              the money
  ───────────            ─────────                 ──────────              ─────────
  Base mainnet     ──►   MLP forecast      ──►    clamp to envelope   ──►   HelmVault
  swap history           (NumPy MLP)                check freshness           (Base Sepolia)
  15-minute bars          │                         check sender              │
                          ▼                         check size                ▼
                     9669 bps LP               4000 bps LP               40% LP, 60% lending
                     (raw, unclamped)          (enforced, on-chain)      (position actually open)
```

The model is never told where the limits are. In cycle 7 it asked for 9669 basis points of
liquidity; the contract wrote 4000, the owner's ceiling, and the vault moved exactly that.

Every cycle has six legs, and each one is a transaction anyone can open:

1. **Trigger.** A cron tick on Lasna; `HelmReactive` opens a cycle and asks the vault for a decision. *(Lasna)*
2. **Ask.** The Reactive callback proxy delivers the call; the vault emits `DecisionRequested`. *(Base Sepolia)*
3. **Proposal.** The agent posts a raw split in `ProposalPosted`. *(Base Sepolia)*
4. **Check.** The enforcer clamps, refuses or vetoes it and emits `ProposalEvaluated`. *(Lasna)*
5. **Callback.** The enforcer asks the vault to act through the callback proxy. *(Base Sepolia)*
6. **Result.** The vault moves and emits `Rebalanced`, or the enforcer emits `NoTrade`. *(Base Sepolia)*

Cycle 7, end to end: opened [`0xf8548d…`](https://lasna.reactscan.net/tx/0xf8548d12fa49e91c15056bac9ddf7d582eeab736246379e4fca2f02ee7376f68),
asked [`0x0fc56e…`](https://sepolia.basescan.org/tx/0x0fc56e632164a1d7941c179e3d33d4ed16e07037a29cee4b0aebb60b62d4481c),
proposed [`0xd86e97…`](https://sepolia.basescan.org/tx/0xd86e97d01c716e33d2f193779cc7e2324f659f3fae81f40448aba21a0e5a468c),
clamped 9669 → 4000 [`0x0ed24a…`](https://lasna.reactscan.net/tx/0x0ed24a17a6f20cecf751913755d6aa5b9f0cb0a37c3fb66c3c86f7aaa625cd5f),
rebalanced [`0xca0880…`](https://sepolia.basescan.org/tx/0xca0880155d019e507a8839536fa67535c0541db91cfab603b71a787a3b46d0ff).
Cycle 8 is the contract acting with no proposal: an autonomous exit at 9012 bps of volatility,
[`0x4111d6…`](https://lasna.reactscan.net/tx/0x4111d6ae5548e17a4198c4df4a4f339f8c46053d1cfd53f799f36a22df3b4385) →
[`0x8256bc…`](https://sepolia.basescan.org/tx/0x8256bc064ca65f6adc98dcdae544e18b611772cba42ec72cac8de81f1f9d24e9).

The envelope in this deployment:

| Limit | Value | What it stops |
| --- | --- | --- |
| LP share | 0 – 4000 bps | more than 40% of the vault in liquidity |
| LP range width | 500 – 4000 bps | a position too narrow or too wide to be sensible |
| Cooldown | 20 s | two rebalances in the same breath |
| Volatility exit | 1200 bps | staying in liquidity through a volatility break |
| Minimum trade | 1000 bps | paying gas and price impact to move dust |
| Freshness window | 600 s | acting on a price the market has already left |

**Why Reactive.** The rules have to be woken by the chain and run where nobody can edit them.
A Reactive contract is called by the network when an event it subscribed to arrives; the
callback proxy carries its decision across to the vault on Base Sepolia with the enforcer's
address injected as the caller; and every decision is an event with a transaction hash.

The vault on Base Sepolia is the only contract that holds or moves funds. It accepts
money-moving calls only through the callback proxy from the enforcer, for a cycle it has not
spent, and it pre-approves exactly two venues. The owner can pause it, withdraw, and rotate the
agent key. The full design is in [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md); what the
contracts trust and enforce is in [`docs/SECURITY.md`](docs/SECURITY.md).

## Verify it yourself in 30 seconds

No clone, no wallet:

```bash
# The live loop, read from both chains (cycle and graded grow every cycle)
curl -s https://helmtheta.vercel.app/api/state | jq -c '{cycle: .reactive.cycleId, graded: .reactive.gradedForecasts, vaultPaused: .vault.paused, errors}'

# Your limits through the deployed enforcer's bytecode: a 96.69% ask against a 40% ceiling
curl -s "https://helmtheta.vercel.app/api/try?lpMax=4000&ask=9669" | jq -c '{events: [.events[].name], final: .outcome.finalLpShareBps}'

# The vault itself, on Base Sepolia
cast call 0x4211cCccaC705Cb185B19669D626Fd2f93122E98 "paused()(bool)" --rpc-url https://sepolia.base.org
```

`/try` loads the enforcer's deployed code and state from Lasna into an in-process EVM, writes
your limits into its storage and calls `react()` the way the network would. Nothing is sent.

With a clone (see [Run it locally](#run-it-locally)):

```bash
bash scripts/verify-deployment.sh          # bytecode, wiring, limits, reserve, one receipt per full cycle
python3 scripts/check-claims.py            # every published number agrees with docs/CLAIMS.md
```

## Results

Every count below comes from [`docs/CLAIMS.md`](docs/CLAIMS.md), generated by `scripts/claims.py`,
and every transaction hash from [`docs/EVIDENCE.md`](docs/EVIDENCE.md), generated by
`scripts/collect-evidence.py` from both chains. They describe the committed ledger snapshot
(cycles 1–567, taken 06:00 UTC on 5 December 2026); the live figures are on the dashboard.

| Claim | Value |
| --- | --- |
| Cycles opened on chain | **567** |
| Full cycles (opened → asked → proposed → judged → result) | **191** |
| Proposals clamped by the contract | **186** |
| Proposals stopped by the economic veto | **128** (121 vetoes on a measured edge, 7 before it had measured one; [`docs/VETOES.md`](docs/VETOES.md)) |
| Proposals refused before execution | **6** |
| Rebalances that moved funds | **4** |
| Rebalances that opened a liquidity position | **2** (cycles 7 and 412) |
| Autonomous exits (contract acted with no proposal) | **1** |
| Cycles written off unanswered | **375**: 222 host gap (agent suspended), 142 agent error, 7 agent chose not to act, 4 undiagnosed |
| Open → proposal, median | **48 s** |
| Open → enforced, median | **47 s** |

**Uptime, stated from the chain.** The agent answered 191 of 566 cycles over the whole run (34%); 31 of 31 since the host fix at cycle 537 (100%), in the committed ledger snapshot (cycles 1–567, taken 06:00 UTC on 5 December 2026). The live figure is on the dashboard's banner and from `scripts/uptime.py` ([re-run it](#re-run-the-uptime-count-against-the-chain)).
A cycle counts as answered only when the agent's `ProposalPosted` for it is on Base Sepolia. 4 of the 191 answers (cycles 160, 178, 293 and 330) reached the contract after their cycle had expired and were refused as `CYCLE_MISMATCH`; 187 arrived while their cycle was open. Cycle 8, the contract's autonomous exit, opened no proposal window, so the whole run counts 566 of the 567 cycles opened.

**The gaps, by cause.** Every written-off cycle sits in a window classified in
[`deployments/outages.json`](deployments/outages.json) and counted in [`docs/UPTIME.md`](docs/UPTIME.md):

- **Host gap (agent suspended).** The agent runs on a personal Windows laptop under WSL. Closing
  its lid put it to sleep on 30 November–1 December (cycles 196–206, 208–247, 258–292, 294–299),
  2–3 December (353–396, 413–416) and 3–4 December (450–501, 506–516, 529–530); Windows' power
  log and the VM's journal are the evidence. Two video renders ran the VM out of memory on
  4 December (518–521, 523–527). Earlier: a host restart (157–159) and a supervisor killed with
  its terminal (186–190).
- **Agent error.** Bugs in this build: a history-sync backlog (67–134, fixed in `8565eb5`), a
  restart that re-walked old verdicts (343, fixed in `1fe58fd`), DNS failures on the laptop
  (20–64, 161–177, 406; partly mitigated in `05560d3`), Base Sepolia RPC failures (309–316, 503),
  and one cycle missed while the agent waited on the previous one (18).
- **Agent chose not to act.** The stale-history guard refused to post on market data older than
  two bars (138–142, 329, 331).
- **Undiagnosed.** Cycles 300–302 and 304, after the laptop woke on 1 December.

The host causes were fixed at 20:37 UTC on 4 December (lid closed on mains power does nothing,
WSL keeps the VM and distro running with no terminal, 8 GB swap, the agent shielded from the OOM
killer), so cycle 537 is the first cycle of the fixed setup. A Windows restart still pauses the
agent until someone logs in. Each missed cycle is the designed failure mode: the enforcer writes
it off when the freshness window closes, with no callback that moves funds.

**The measured veto.** The enforcer measures the pool's fee yield itself and refuses liquidity
when it does not beat lending by 50 bps. At cycle 307 it measured 33 bps against 300 bps of
lending and cut a 9304 bps ask to zero
([`0x2c5ce411…`](https://lasna.reactscan.net/tx/0x2c5ce4114a8b8978b19ac441ee58b6fdeda9f982d7e379eee6949ad6d8504d31)).
The pool's flow comes from labelled operator swaps, because the testnet pool has no organic
traders; [`docs/VETOES.md`](docs/VETOES.md) lists every measured veto with the readings at the
block before it.

**Forecasts, graded.** The enforcer grades every forecast on chain (`ForecastGraded`).
The committed record holds 185 forecasts graded on chain (cycles 1–567, taken 06:00 UTC on 5 December 2026).
Its running error compares two scales and two markets, so `scripts/grade-forecasts.py`
re-grades the 185 cycles whose next hour is known against the real pool, from the same record,
beside two baselines ([`docs/FORECAST-GRADING.md`](docs/FORECAST-GRADING.md)).
Mean absolute error in basis points, lower is better:

| Forecast | Model | Last value | EWMA (λ 0.94) |
| --- | --- | --- | --- |
| Next-hour volatility, annualised | 9214.5 | 9279.9 | 9310.9 |
| Next-hour fee yield, annualised | 4655.0 | 4290.6 | 5897.6 |

**Forecast skill: comparable to simple baselines on 185 live forecasts; the difference is not statistically significant.**
Block-bootstrap intervals cross zero and Diebold-Mariano p runs from 0.16 to 0.95
([`docs/FORECAST-SIGNIFICANCE.md`](docs/FORECAST-SIGNIFICANCE.md)).

**The backtest.** Real history from the Uniswap v3 ETH/USDC pool on Base mainnet
(`0xd0b53D9277642d899DF5C87A3966A349A798F224`, 5 bps): 7,822 bars of 15 minutes, fitted on the
first 70% and scored on the last 30%, 23.5 days the model never saw.

| Strategy | Total return | Max drawdown | Trades | Fees earned | Rebalance cost |
| --- | --- | --- | --- | --- | --- |
| **Helm (model + contract rules)** | **-4.96%** | -6.63% | 226 | $109 | $3,793 |
| Helm (model alone) | -4.10% | -7.15% | 111 | $140 | $1,029 |
| Best rate now | -25.66% | -25.70% | 438 | $275 | $18,863 |
| Static 50/50 | -6.68% | -8.42% | 0 | $181 | $0 |
| All lending | +0.19% | 0.00% | 0 | $0 | $0 |
| All LP | -13.56% | -16.91% | 0 | $363 | $0 |

- **Helm beats "best rate now" by 20.70 points**, in 4 of 4 windows of the evaluation period.
- **Helm loses to "all lending" by 5.15 points.** The price fell 25.65% over the window, and in
  a market that only falls, holding no liquidity is hard to beat.
- **The contract's veto cost 0.86 points.** It cut average liquidity from 37.6% to 17.0% but
  doubled the trades. A veto that moves the position has to pay for the move; it needs
  hysteresis or a cost-aware threshold.
- The backtest does not simulate the volatility exit. The full report is
  [`docs/BENCHMARK.md`](docs/BENCHMARK.md); `bash scripts/reproduce-backtest.sh` re-runs it from
  the pinned snapshot and compares every field.

**Scripted moves, labelled.** A testnet has no organic market. Twenty-seven moves were made by
the operator: two 25,000 USD and 22 labelled 10 USD market-maker swaps that give the pool flow,
one proposal for an already-spent cycle (refused, `CYCLE_MISMATCH`), one price shock that
triggered the autonomous exit, and one replay of 16 real Base mainnet bars that the contract
moved funds in and out on (cycles 412 and 419). They are listed in
[`deployments/scenarios.json`](deployments/scenarios.json) and labelled in the dashboard. The
contract's reactions are real transactions; none of the moves is a return. The vault's reported
value rose after the shock because the exit redeemed the position at the shocked price; that is
an artefact, not yield.

**The first run (v1), kept as history.** The first deployment was retired for the current one;
its record is in `deployments/base-sepolia-v1.json` and
[`docs/DEPLOYMENTS.md`](docs/DEPLOYMENTS.md).

| v1 metric | Value |
|---|---|
| Cycles opened on chain | 807 (v1) |
| Full cycles | 171 (v1) |
| Cycles written off unanswered | 634 (v1) |
| Longest unanswered run | 586 cycles (182–767, 17–24 Nov) (v1) |

The 586-cycle run (v1) is the week the v1 agent process was down. The enforcer kept opening
cycles on its cron subscription and wrote each one off when its freshness window (600 s) (v1)
closed: no proposal, no callback that moved funds, no manual intervention.

## What's real vs simplified

| Part | Real | Simplified, and why |
| --- | --- | --- |
| Reactive enforcer | Deployed on Lasna; every trigger, check, clamp, veto and callback is an on-chain transaction | — |
| Vault and callbacks | Deployed on Base Sepolia; money-moving calls are accepted only from the Reactive callback proxy and the enforcer | Testnet funds; unaudited code, so no mainnet |
| Lending and liquidity positions | Real contracts the vault calls | Helm's own mock pools, not Aave or Uniswap |
| Market events on the live pool | Each one triggers the real loop | Scripted and labelled: the testnet pool has no organic traders |
| The model | A NumPy network trained on real Base mainnet ETH/USDC history, running in the agent on each cycle it answers | Small; loses to plain lending on the one falling-market window we could backtest |
| On-chain forecast grading | `ForecastGraded` runs live: the contract grades the previous answered cycle's forecast each time it judges a new proposal | Its running error compares two scales and two markets, so the skill measure is the off-chain re-grade |
| Plain-English explanations | Claude, paid per call through Kite Passport; it never chooses an amount | Falls back to a deterministic template when the paid call fails; in the committed evidence snapshot, 66 of 191 answered cycles had an explanation from the language model |
| Where the agent runs | A personal Windows laptop under WSL, as a systemd service; every cycle it answers is on chain | A host restart pauses it until someone logs in, and it has documented host gaps, mostly in cycles 196–299, 353–396, 413–416 and 450–530 ([`docs/UPTIME.md`](docs/UPTIME.md)). It answered 191 of 566 cycles over the whole run (34%); 31 of 31 since the host fix at cycle 537 (100%). Missed cycles are written off by the contract without moving funds. A production deployment would run the agent on a hosted VM |
| Setting the limits | Enforced by the contract | Set with `scripts/set-limits.sh`; there is no wallet flow in the dashboard |

Forecasts have a large absolute error at this one-hour horizon for every method: mean absolute error volatility 9214.5 bps against last value 9279.9 and EWMA 9310.9, fee yield 4655.0 bps against last value 4290.6 and EWMA 5897.6; the model is not significantly better than either baseline, and the contract's limits, not the forecast, protect the funds.

## Repository layout

| Path | What is in it |
| --- | --- |
| `contracts/src/HelmReactive.sol` | the enforcer: triggers, clamp layers, veto, exit, forecast grading |
| `contracts/src/HelmVault.sol` | the vault: the only contract that holds or moves funds |
| `contracts/test/` | Foundry tests for every reactive rule and the vault's money paths |
| `agent/helm_agent/` | the model, the agent loop, the backtest and the replay driver |
| `agent/ledger/` | the chain-verified record and the committed ledger snapshot |
| `dashboard/` | the Next.js dashboard, `/try` and `/proof.json` |
| `deployments/` | addresses, limits, outage windows, scripted scenarios |
| `scripts/` | deploy, verify, collect evidence, generate claims, the claims guard |
| `docs/` | architecture, security, deployments, evidence, claims, uptime, benchmark, forecast grading |
| `VERIFY.md` | a step-by-step path from the dashboard to the transactions |

## Run it locally

### Run it from a fresh clone

| Tool | Version | Used by |
| --- | --- | --- |
| [Foundry](https://getfoundry.sh) (`forge`, `cast`) | 1.9.0 | contract tests, bytecode check, every RPC read in the gate |
| [uv](https://docs.astral.sh/uv/) and Python | Python ≥ 3.11 | the agent, its tests, the gate's receipt and bytecode checks |
| Node.js | **24** (`.nvmrc`) | the dashboard; Node 22 builds without type stripping fail with `ERR_NO_TYPESCRIPT` |

```bash
git clone https://github.com/Alpha-Hackathon-Grinding-Society/helm.git && cd helm
(cd contracts && forge build)           # writes contracts/out, which the bytecode check compares
(cd agent && uv sync --extra dev)       # creates agent/.venv, which the gate and pytest use
(cd dashboard && npm ci)
bash scripts/verify-deployment.sh       # checks the live deployment; exits non-zero on any failure
```

If a step is skipped, the gate stops before checking anything, names what is missing and exits 2.

### Run the tests

```bash
cd contracts && forge test                      # 56 tests
cd agent && .venv/bin/python -m pytest tests   # 199 tests
cd dashboard && npm test                        # 76 tests
```

### Re-run the uptime count against the chain

```bash
agent/.venv/bin/python scripts/collect-evidence.py   # reads Lasna and Base Sepolia from the deployment blocks; rewrites agent/ledger/chain-events.jsonl and docs/EVIDENCE.md
agent/.venv/bin/python scripts/uptime.py             # whole run, last 24 hours and post-fix shares; writes docs/UPTIME.json and docs/UPTIME.md
```

With a committed snapshot present, `uptime.py` counts up to the snapshot's last cycle so the
figures match it; delete `agent/ledger/snapshots/snapshot.json` in your clone to count up to the
chain head.

### Run the dashboard

```bash
cd dashboard && npm install && npm run dev   # http://localhost:3000
```

It reads both chains server-side and the committed record from the repository; no database and
no API keys.

### Run the agent against a deployment

```bash
cd agent
export HELM_AGENT_PRIVATE_KEY=...      # the agent key: proposals only, no funds
export HELM_RPC_URL=https://base-sepolia-rpc.publicnode.com
python -m helm_agent.cli --no-sync     # --no-llm for the template explanation only
```

### Run the backtest

```bash
bash scripts/reproduce-backtest.sh     # re-trains and re-scores from the pinned snapshot; compares every field
```

### Deploy it yourself

```bash
bash scripts/deploy.sh          # markets, enforcer, vault, wiring, limits, funding
bash scripts/setup-vault.sh     # fund the vault, the market maker and the callback reserve
bash scripts/topup-lreact.sh    # keep the enforcer's lREACT reserve alive
```

`scripts/deploy.sh` reads a funded Sepolia key from `~/.helm/keys/` (outside the working tree;
override with `HELM_KEYS`).

## License

MIT, see [`LICENSE`](LICENSE).
