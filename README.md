<div align="center">

<img src="docs/brand/helm-overview.jpg" alt="Helm's live dashboard: the latest cycle's verdict gauge, with the model's ask, the owner's limits and what the contract enforced" width="760" />

# Helm

[![MIT](https://img.shields.io/badge/license-MIT-black)](LICENSE)
![tests](https://img.shields.io/badge/tests-311%20passing-2FA46A)
![networks](https://img.shields.io/badge/networks-Reactive%20Lasna%20·%20Base%20Sepolia-8a5a14)
[![live](https://img.shields.io/badge/live-dashboard-1b1512)](https://helmtheta.vercel.app)
![stack](https://img.shields.io/badge/Solidity%20·%20Python%20·%20Next.js-3c332e)

### The model proposes. **The contract decides.**

Letting an AI manage money today means trusting the agent and the server it runs on. Helm moves
the limits out of the agent and onto the chain: a neural network proposes how much of a
stablecoin vault goes into liquidity every cycle, and a **Reactive contract checks each
proposal on-chain**, clamping, refusing or vetoing it before any funds move. If the agent goes
silent, the money stays put. Live on **Reactive Lasna** and **Base Sepolia** right now.

**[ Watch the demo ↗ ](https://helmtheta.vercel.app/helm-demo.mp4)** · **[ Live app ↗ ](https://helmtheta.vercel.app)** · **[ Try your own limits ↗ ](https://helmtheta.vercel.app/try)** · **[ Verify it yourself ↗ ](#verify-it-yourself-in-30-seconds)**

Built for the **Reactive Omni Buildathon**, track *Reactive Meets AI*.

</div>

---

## ▶ Demo

<https://helmtheta.vercel.app/helm-demo.mp4>

The video is under three minutes and follows the script in
[`docs/DEMO-SCRIPT.md`](docs/DEMO-SCRIPT.md): the problem, the risk envelope, the live loop,
a proposal clamped on-chain, and the backtest against the baselines. It is silent, with the
argument carried by title cards and the interface; the committed file is
[`docs/helm-demo.mp4`](docs/helm-demo.mp4) and the recorder that made it is
[`scripts/demo-video.mjs`](scripts/demo-video.mjs).

The committed recording is of the **v2** run: the live dashboard, Cycle 7 clamped on chain
from 9669 to 4000 bps with the `ProposalClamped` topic, Cycle 19 refused as `STALE`, and
both plain-English explanations. It is 128.28 s, silent, 1280×720 H.264, sha256
`88ea643b…cc64`.

### Try it with your own limits

[`/try`](https://helmtheta.vercel.app/try) runs your limits through Helm's deployed
enforcer bytecode, fetched from Lasna. Read-only: no transaction is sent, no funds move. It
loads the contract's code and state from the latest Lasna block into an in-process EVM,
writes your limits into its storage, and calls `react()` with a proposal the way the
Reactive Network would; the answer is the contract's own events, shown next to the real
cycle where the same rule fired. The same answer is JSON at `/api/try`. The dashboard holds
no copy of the rule: `npm run test:live` checks that the bytecode reproduces every recorded
verdict from historical state.

---

## Table of contents

- [Demo](#-demo)
- [The problem](#the-problem)
- [What Helm is](#what-helm-is)
- [Verify it yourself in 30 seconds](#verify-it-yourself-in-30-seconds)
- [AI proposes, contract enforces](#ai-proposes-contract-enforces)
- [The cycle log](#the-cycle-log)
- [Scripted scenarios](#scripted-scenarios)
- [The backtest](#the-backtest)
- [Architecture](#architecture)
- [Safety](#safety)
- [What's real vs simplified](#whats-real-vs-simplified)
- [Tech stack](#tech-stack)
- [How to run it](#how-to-run-it)
- [Repository map](#repository-map)
- [Documentation](#documentation)
- [License](#license)

---

## The problem

Yield optimisers chase today's best rate and are wrong an hour later. A risk manager wants
the opposite: a position they approve once, and a machine that cannot talk them into
anything outside it. An AI agent with a wallet makes this worse, not better: on its worst
day nothing stands between its output and the money except the agent itself.

## What Helm is

Helm splits a stablecoin vault between a lending position and a liquidity position, and
puts the limit between the model and the money.

- **The model proposes.** A small NumPy multilayer perceptron forecasts next-hour
  volatility and yield from real Base mainnet history and turns that into a split.
- **The contract disposes.** A Reactive contract on Reactive Lasna checks every proposal
  against the envelope the user signed, clamps it if it is out of range, refuses it if it
  is stale or from the wrong sender, and skips it if the trade is too small to be worth it.
- **The contract can act alone.** If the volatility the contract measures itself breaches
  the user's exit level, it pulls the vault to zero liquidity without asking the model
  anything. If the agent goes silent, the funds stay where they are — and the exit rule
  still works. On the live deployment this has fired once, in reaction to a labelled
  scripted price shock; real 15-minute moves in the replayed history never reach the
  1,200 bps exit level.

| | |
| --- | --- |
| Reactive enforcer (Lasna testnet, chain 5318007) | [`0xcc7F393dB71703D3E1124863fC57C9445F0De211`](https://lasna.reactscan.net/address/0xcc7F393dB71703D3E1124863fC57C9445F0De211) |
| Vault (Base Sepolia, chain 84532) | [`0x4211cCccaC705Cb185B19669D626Fd2f93122E98`](https://sepolia.basescan.org/address/0x4211cCccaC705Cb185B19669D626Fd2f93122E98) |
| Agent (proposals only; holds no funds) | [`0x994E360C9bd0863Ef17Bc5Fd23e7dEa1284Da682`](https://sepolia.basescan.org/address/0x994E360C9bd0863Ef17Bc5Fd23e7dEa1284Da682) |
| Live dashboard | <https://helmtheta.vercel.app> |
| Demo video (2 min 08 s, v2 run) | <https://helmtheta.vercel.app/helm-demo.mp4> |
| Repository | <https://github.com/Alpha-Hackathon-Grinding-Society/helm> |
| Historical first run (v1), 16–25 Nov 2026 | [`docs/DEPLOYMENTS.md`](docs/DEPLOYMENTS.md) |
| Licence | MIT |

**Reviewing this entry:** [`JUDGES.md`](JUDGES.md) is a ten-minute path from the live
dashboard to the clamped and refused transactions, with what each criterion should be
judged on and what this entry does not hide. The machine-readable bundle is
`/proof.json`; the one-command live check is `bash scripts/verify-deployment.sh`.

Everything below is measured, not asserted. The run totals — cycles, full cycles, clamps,
vetoes, refusals, rebalances, exits and test counts — come from
[`docs/CLAIMS.md`](docs/CLAIMS.md), which is generated by `scripts/claims.py` from the
artifacts themselves; every transaction hash comes from
[`docs/EVIDENCE.md`](docs/EVIDENCE.md), which is generated by `scripts/collect-evidence.py`
by reading both chains. The README does not type its own totals.

## Verify it yourself in 30 seconds

No clone, no wallet. The first two read the live deployment through the dashboard's API; the
third asks Base Sepolia directly.

```bash
# The live loop, read from both chains (cycle and graded grow every cycle)
curl -s https://helmtheta.vercel.app/api/state | jq -c '{cycle: .reactive.cycleId, graded: .reactive.gradedForecasts, vaultPaused: .vault.paused, errors}'
# → {"cycle":448,"graded":141,"vaultPaused":false,"errors":[]}

# Your limits through the deployed enforcer's bytecode: a 96.69% ask against a 40% ceiling
curl -s "https://helmtheta.vercel.app/api/try?lpMax=4000&ask=9669" | jq -c '{events: [.events[].name], final: .outcome.finalLpShareBps}'
# → {"events":["ProposalEvaluated","ProposalClamped","NoTrade"],"final":0}
#   cut to the 40% ceiling, then vetoed: the fee edge the contract measured on chain is 0

# The vault itself, on Base Sepolia
cast call 0x4211cCccaC705Cb185B19669D626Fd2f93122E98 "paused()(bool)" --rpc-url https://sepolia.base.org
# → false
```

With a clone (Foundry and the agent's Python environment, see [How to run it](#how-to-run-it)):

```bash
bash scripts/verify-deployment.sh          # → 31 checks, all passed.
python3 scripts/grade-forecasts.py         # → the forecast re-grade below, from the committed snapshot
python3 scripts/check-claims.py            # → every published number agrees with docs/CLAIMS.md
```

---

## AI proposes, contract enforces

This is the whole design, and it is worth reading twice because everything else in this
repository follows from it.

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

The model is never told where the limits are. It posts what it thinks — 9669 basis points
of liquidity in cycle 7 of the run below — and the contract answers with what the user agreed to.
The proposal is not a request that the contract may or may not honour; it is an input to a
function whose output the model cannot influence.

Three things follow, and all three are visible on-chain:

1. **The model can be wrong.** It is wrong most of the time. In the evaluation window its
   allocation was off by 41.89% of the vault on average. That is why the contract clamps.
2. **The model can be malicious.** The agent key can post proposals and nothing else. It
   holds no funds, it cannot call the vault's money functions, and every proposal it posts
   is checked against the envelope before it can move a cent.
3. **The model can be absent.** Turn the agent off and the vault holds its position. The
   volatility exit rule lives in the contract and keeps working — cycle 8 below is the
   contract pulling the vault to zero liquidity on its own, with no proposal in sight.

The envelope the user signs, in this deployment:

| Limit | Value | What it stops |
| --- | --- | --- |
| LP share | 0 – 4000 bps | more than 40% of the vault in liquidity |
| LP range width | 500 – 4000 bps | a position too narrow or too wide to be sensible |
| Cooldown | 20 s | two rebalances in the same breath |
| Volatility exit | 1200 bps | staying in liquidity through a volatility break |
| Minimum trade | 1000 bps | paying gas and price impact to move dust |
| Freshness window | 600 s | acting on a price the market has already left behind |

---

## The cycle log

The loop has six legs, and every one of them is a transaction a judge can open:

1. **Trigger** — the cron emitter ticks on Lasna; `HelmReactive` opens a cycle and asks the
   vault for a decision. *(Lasna)*
2. **Ask** — the Reactive callback proxy delivers that call to the vault on Base Sepolia;
   the vault reads its own position and emits `DecisionRequested`. *(Base Sepolia)*
3. **Proposal** — the agent answers with a raw split and posts `ProposalPosted`. The agent
   key cannot move funds. *(Base Sepolia)*
4. **Check** — the reactive contract reads the proposal, clamps it to the envelope, and
   emits `ProposalEvaluated` with the bits of the clamp it applied. *(Lasna)*
5. **Callback** — the contract asks the vault to act, through the callback proxy. *(Base Sepolia)*
6. **Result** — the vault moves the position and emits `Rebalanced`, or it does not move and
   the contract emits `NoTrade`. *(Base Sepolia)*

Five cycles out of the run, picked by rule rather than by hand — the first one that opened
a liquidity position, the first one the contract refused, the first autonomous exit, the
first one the economic veto stopped, and the fastest complete cycle:

| Case | Cycle | Opened (Lasna) | Asked (Base) | Posted (Base) | Judged (Lasna) | Result |
| --- | --- | --- | --- | --- | --- | --- |
| opened a liquidity position | 7 | [`0xf8548d…`](https://lasna.reactscan.net/tx/0xf8548d12fa49e91c15056bac9ddf7d582eeab736246379e4fca2f02ee7376f68) | [`0x0fc56e…`](https://sepolia.basescan.org/tx/0x0fc56e632164a1d7941c179e3d33d4ed16e07037a29cee4b0aebb60b62d4481c) | [`0xd86e97…`](https://sepolia.basescan.org/tx/0xd86e97d01c716e33d2f193779cc7e2324f659f3fae81f40448aba21a0e5a468c) | [`0x0ed24a…`](https://lasna.reactscan.net/tx/0x0ed24a17a6f20cecf751913755d6aa5b9f0cb0a37c3fb66c3c86f7aaa625cd5f) | 9669 → 4000 bps (LP_ABOVE_MAX) · [`0xca0880…`](https://sepolia.basescan.org/tx/0xca0880155d019e507a8839536fa67535c0541db91cfab603b71a787a3b46d0ff) |
| the contract refused the proposal | 5 | [`0x274c0b…`](https://lasna.reactscan.net/tx/0x274c0bc44b8fd358dddbd42a3f01252c319747cc2abf312a479817927de6c2cb) | [`0x8550dd…`](https://sepolia.basescan.org/tx/0x8550dd846e5a76368b9af9dba967decda53e9632a7087a5dc329ad3a85ededa7) | [`0x765465…`](https://sepolia.basescan.org/tx/0x76546574a154352d1a6b902a3131bb5af966c802bc2057436f233ea484e029a1) | [`0xfd2343…`](https://lasna.reactscan.net/tx/0xfd23438fdd75877a31cfb49007413aea0a6852367b5a21b5827f53640d50b711) | refused: CYCLE_MISMATCH · [`0xfd2343…`](https://lasna.reactscan.net/tx/0xfd23438fdd75877a31cfb49007413aea0a6852367b5a21b5827f53640d50b711) |
| the contract acted with no proposal | 8 | — | — | — | [`0x4111d6…`](https://lasna.reactscan.net/tx/0x4111d6ae5548e17a4198c4df4a4f339f8c46053d1cfd53f799f36a22df3b4385) | autonomous exit at 9012 bps of volatility, no proposal involved · [`0x8256bc…`](https://sepolia.basescan.org/tx/0x8256bc064ca65f6adc98dcdae544e18b611772cba42ec72cac8de81f1f9d24e9) |
| the economic veto stopped it | 1 | [`0xbdf660…`](https://lasna.reactscan.net/tx/0xbdf6605e875d0479c4a80d9606aaf0d5353de8ca68b386065ef8e9ac13da9cb6) | [`0x9061bd…`](https://sepolia.basescan.org/tx/0x9061bd5ab5bcaff8b4dd7cb69d8abf6ace5541af60dd1ad6584510889f942af6) | [`0x5dd032…`](https://sepolia.basescan.org/tx/0x5dd032c55a7a8481987a5818a7ea5c6a152bd8d5773c97f9ab026099ee74e59e) | [`0x2e3d77…`](https://lasna.reactscan.net/tx/0x2e3d770c64dbbf17a904dae5518f25a6a16c4c22de9adda12683219c97fd606c) | 9777 → 0 bps (LP_ABOVE_MAX, ECONOMIC_VETO) · [`0x2e3d77…`](https://lasna.reactscan.net/tx/0x2e3d770c64dbbf17a904dae5518f25a6a16c4c22de9adda12683219c97fd606c) |
| the fastest complete cycle | 7 | [`0xf8548d…`](https://lasna.reactscan.net/tx/0xf8548d12fa49e91c15056bac9ddf7d582eeab736246379e4fca2f02ee7376f68) | [`0x0fc56e…`](https://sepolia.basescan.org/tx/0x0fc56e632164a1d7941c179e3d33d4ed16e07037a29cee4b0aebb60b62d4481c) | [`0xd86e97…`](https://sepolia.basescan.org/tx/0xd86e97d01c716e33d2f193779cc7e2324f659f3fae81f40448aba21a0e5a468c) | [`0x0ed24a…`](https://lasna.reactscan.net/tx/0x0ed24a17a6f20cecf751913755d6aa5b9f0cb0a37c3fb66c3c86f7aaa625cd5f) | 9669 → 4000 bps (LP_ABOVE_MAX) · [`0xca0880…`](https://sepolia.basescan.org/tx/0xca0880155d019e507a8839536fa67535c0541db91cfab603b71a787a3b46d0ff) |

Read those hashes in order and you are reading the system: a cycle opens, the vault is
asked, the model says 9669, the contract says 4000, and 40% of a 100,000 USD vault moves
into the liquidity position. The refused row is the guard, not a failure: a **second**
proposal was posted for a cycle that had already been spent — the operator did that on
purpose, and it is listed in the scripted scenarios below — and the contract threw it away.
The agent's own proposal for cycle 5 was judged normally.

### The whole run

| | |
| --- | --- |
| Cycles opened on chain | **536** |
| Complete cycles (opened → asked → proposed → judged → result) | **160**: 152 no-trade, 5 refused by rule, 3 rebalanced. A sixth rejection event is a second proposal for the already-spent cycle 5, so it is not a sixth complete cycle |
| Proposals clamped by the contract | **155** |
| Proposals stopped by the economic veto | **97** (90 on an edge the contract had measured, 7 before it had measured one; [`docs/VETOES.md`](docs/VETOES.md)) |
| Proposals refused before execution | **6** |
| Rebalances that moved funds | **4** (2 of them opened a liquidity position: cycles 7 and 412) |
| Autonomous exits, with no proposal involved | **1** |
| Cycles written off unanswered | **375**: 222 host gap (agent suspended), 142 agent error, 7 agent chose not to act, 4 undiagnosed ([`docs/UPTIME.md`](docs/UPTIME.md)) |
| Cycles answered | The agent answered 174 of 549 cycles over the whole run (32%); 14 of 14 since the host fix at cycle 537 (100%) |
| Open → proposal, median | **51 s** |
| Open → enforced, median / worst | **50 s** / **516 s** |

The complete table, every cycle with every hash, is in
[`docs/EVIDENCE.md`](docs/EVIDENCE.md), and the machine-readable version of the same data
is in [`agent/ledger/chain-events.jsonl`](agent/ledger/chain-events.jsonl). The deployment
record names the agent's ledger, so the generator and the agent cannot disagree about which
file is the run's record.

The 375 written-off cycles are not hidden and they are not one number. Each one sits in a
window classified in [`deployments/outages.json`](deployments/outages.json), rendered with its
evidence in [`docs/EVIDENCE.md`](docs/EVIDENCE.md) and counted in [`docs/UPTIME.md`](docs/UPTIME.md):
222 host gap (agent suspended), 142 agent error, 7 agent chose not to act, 4 undiagnosed.

- **Host gap (agent suspended).** The agent runs on a personal Windows laptop under WSL.
  Closing its lid put it to sleep on 30 November and 1 December (cycles 196–206, 208–247,
  258–292, 294–299), on 2–3 December (353–396, 413–416) and on 3–4 December (450–501,
  506–516, 529–530); Windows' own power log (Kernel-Power 42, "Button or Lid") and the VM's
  journal are the evidence. On 4 December two ffmpeg renders of the demo film ran the VM out
  of memory (518–521, 523–527). Earlier, a host restart (157–159) and a supervisor killed with
  its starting terminal (186–190, fixed by the systemd unit).
- **Agent error.** This build's own bugs: a history-sync backlog (67–134, fixed in `8565eb5`)
  and a restart that re-walked old verdicts (343, fixed in `1fe58fd`); DNS failures on the
  laptop it could not get past (20–64, 161–177, 406; partly mitigated in `05560d3`); Base
  Sepolia RPC failures (309–316, 503); and one cycle missed while it waited on the previous
  one (18).
- **Agent chose not to act.** The stale-history guard refused to post on market data older
  than two bars (138–142, 329, 331).
- **Undiagnosed.** Cycles 300–302 and 304, after the laptop woke on 1 December. Listed, not
  guessed.

The host causes were fixed at 20:37 UTC on 4 December, so **cycle 537 is the first cycle of
the fixed setup**: closing the lid on mains power does nothing, WSL keeps the VM and the
distro running with no terminal open, swap is 8 GB, and the agent is shielded from the OOM
killer. A Windows restart still pauses the agent until someone logs in. The agent now writes
every gap it lives through to `agent/ledger/host-gaps.jsonl`, and the dashboard opens with a
banner that says when it last answered and turns into an alert after 45 minutes of silence.

Counted against every settled cycle the enforcer opened, the agent answered 174 of 549 cycles over the whole run (32%); 14 of 14 since the host fix at cycle 537 (100%), in the committed ledger snapshot (cycles 1–550, taken 00:46 UTC on 5 December 2026). The live figure is on the dashboard's banner and from `scripts/uptime.py` ([re-run it](#re-run-the-uptime-count-against-the-chain)). The
post-fix share measures the setup the entry now runs on, so it is stated beside the whole-run
share, never alone. A testnet agent on one laptop is the weakest part of this entry, and the
record says so. The expiry itself is designed behaviour: the enforcer keeps opening cycles
and writes each one off when the freshness window closes, with no proposal and no callback
that moves funds. The model is an input, not a dependency.

### The measured veto, on chain

The economic veto has two paths. 7 vetoes came before the contract had measured any fee edge (cycles 1–6 at the start of the run, and cycle 411, just as the replay reset the observation window), and an unmeasured edge is not a positive edge.
The measured path fired 104 times, each on the enforcer's own fee samples — samples taken from operator-made swaps
(the labelled market-maker swaps and the history replay below), because the mock pool has
no organic traders. [`docs/VETOES.md`](docs/VETOES.md), generated by
`scripts/measured-vetoes.py`, lists all 58 with `feeEdgeMeasured()`, the fee APR and the edge
the enforcer reported at the block before each verdict. The first eight measured vetoes:

| Cycle | Verdict block | Fee APR measured | Lending rate | Volatility | Model → final | Mask | Transaction |
| --- | ---: | ---: | ---: | ---: | --- | --- | --- |
| 307 | 9,731,036 | 33 bps | 300 bps | 412 bps | 9304 → 0 bps | 33 (`LP_ABOVE_MAX \| ECONOMIC_VETO`) | [`0x2c5ce411…`](https://lasna.reactscan.net/tx/0x2c5ce4114a8b8978b19ac441ee58b6fdeda9f982d7e379eee6949ad6d8504d31) |
| 308 | 9,732,040 | 12 bps | 300 bps | 412 bps | 9302 → 0 bps | 33 (`LP_ABOVE_MAX \| ECONOMIC_VETO`) | [`0x3f8bf936…`](https://lasna.reactscan.net/tx/0x3f8bf936951a07976ce56c4ca60d1a44fe8f085c51f3ee73f51d9cc7a4c4f031) |
| 317 | 9,741,367 | 1 bps | 300 bps | 412 bps | 3451 → 0 bps | 32 (`ECONOMIC_VETO`) | [`0x5083ae1b…`](https://lasna.reactscan.net/tx/0x5083ae1beafa115593c946aca7c2eb635811d8e9f312f7337efc69b2b15046a6) |
| 318 | 9,742,075 | 1 bps | 300 bps | 412 bps | 7145 → 0 bps | 33 (`LP_ABOVE_MAX \| ECONOMIC_VETO`) | [`0xf454904f…`](https://lasna.reactscan.net/tx/0xf454904fd0bd1cd3d587c4bf07dbe3ea529c5e927174cafef6bf1ca381c2cdd1) |
| 319 | 9,743,024 | 1 bps | 300 bps | 412 bps | 4950 → 0 bps | 33 (`LP_ABOVE_MAX \| ECONOMIC_VETO`) | [`0x7bbf0582…`](https://lasna.reactscan.net/tx/0x7bbf0582d74147e69a3afc0b0ad73be90a7f3e6f10ee954b5ae127be0bda9dcc) |
| 320 | 9,744,361 | 1 bps | 300 bps | 412 bps | 7961 → 0 bps | 33 (`LP_ABOVE_MAX \| ECONOMIC_VETO`) | [`0xceddc818…`](https://lasna.reactscan.net/tx/0xceddc818788d10b66d1828024b64cd2b9ee3bcfd66c294f173f6fad18b46f39f) |
| 321 | 9,745,026 | 1 bps | 300 bps | 412 bps | 3347 → 0 bps | 32 (`ECONOMIC_VETO`) | [`0x07f154a0…`](https://lasna.reactscan.net/tx/0x07f154a0f410443915a624c38a7206d5294fea0f8e8508d35c57926988c23de1) |
| 322 | 9,746,051 | 1 bps | 300 bps | 412 bps | 2685 → 0 bps | 32 (`ECONOMIC_VETO`) | [`0x0996d1dd…`](https://lasna.reactscan.net/tx/0x0996d1dd0e850a20b6d0811f2b3ec0b1ac89d3bae77fd3aae4bf74253cc1c45f) |

At the block immediately before each verdict, `feeEdgeMeasured()` returned `true`, the
enforcer held 22 fee samples, and volatility was 412 bps — below the 1,200 bps exit, so the
veto was reached on the fee edge rather than on volatility. The fee APR decays as the fee
window rolls forward: 33 bps at cycle 307, 12 bps at 308, and 1 bps at each of the six
cycles 317–322. No funds moved in any of these eight. The pool's flow was supplied by 22 labelled $10 market-maker swaps,
recorded in `deployments/scenarios.json`; they are scripted, not organic, and lower the
measured volatility so that the economic veto can be exercised at all.

The worst proposal latency is cycle 160: **5.3 hours**. It was posted while the host was
recovering from the DNS outage, and the contract refused it with `CYCLE_MISMATCH` rather
than acting on a forecast from another era. It is left in rather than trimmed, because it
is the clearest demonstration that the freshness rule is enforced, not documented.

Most cycles end in a no-trade, and that is the correct answer: the model asks for about
9,700 bps and the envelope says 4000, and once the vault is already at 4000 there is nothing
left to do. The contract says so explicitly with a `NoTrade` event rather than pretending to
trade.

### The v1 run, kept as history

The first deployment (16–25 Nov 2026) (v1) is still on chain and is labelled v1 everywhere:
vault `0x9ED8…`, enforcer `0xf24f…`. It is not the deployment the numbers above describe,
and none of its numbers is used as v2 performance.

| v1, for the record | |
| --- | --- |
| Cycles opened on chain | 807 (v1) |
| Full cycles | 171 (v1) |
| Proposals clamped | 170 (v1) |
| Proposals stopped by the economic veto | 140 (v1) |
| Rebalances that moved funds | 4 (2 opened a liquidity position) (v1) |
| Autonomous exits | 1 (v1) |
| Cycles written off unanswered | 634 (v1) |
| Longest unanswered run | 586 cycles (182–767, 17–24 Nov) (v1) |

The 586-cycle run (v1) is the week the v1 agent process was down. The enforcer kept opening
cycles on its cron subscription and wrote each one off when its freshness window (600 s) (v1)
closed — no proposal, no callback that moved funds, no manual intervention. It is kept in
the record because it is the clearest evidence that the contract stays safe when the AI is
not there. The v1 vault's reported peak of $126,853.75 (v1) came from a scripted mock price
shock, not yield; the same artefact appears in v2 and is labelled in the next section.

## Scripted scenarios

A testnet has no organic market. Twenty-seven moves in this run were made by the operator on
purpose. They are listed here, in [`deployments/scenarios.json`](deployments/scenarios.json),
in [`docs/EVIDENCE.md`](docs/EVIDENCE.md) and in [`docs/CLAIMS.md`](docs/CLAIMS.md); the
registry is the single source and every generator reads it.

| # | What | Size | Base transaction | Contract's reaction |
| --- | --- | --- | --- | --- |
| market_maker_swap-1 | market-maker swap | $25,000 | [`0xa714d4…`](https://sepolia.basescan.org/tx/0xa714d4761c159f52069278b8b515a6220c382644a9cf2f0463a78c0f6972a08e) | — |
| market_maker_swap-2 | market-maker swap | $25,000 | [`0x64e871…`](https://sepolia.basescan.org/tx/0x64e8712d9c3c301fbd7e88703a5c62200bce6718e81330b1f4fcfab58473fd95) | — |
| rejected_proposal-1 | proposal for a spent cycle | cycle 5 | [`0x765465…`](https://sepolia.basescan.org/tx/0x76546574a154352d1a6b902a3131bb5af966c802bc2057436f233ea484e029a1) | [`0xfd2343…`](https://lasna.reactscan.net/tx/0xfd23438fdd75877a31cfb49007413aea0a6852367b5a21b5827f53640d50b711) (CYCLE_MISMATCH) |
| price_shock-1 | price shock | 18,000 bps | [`0x7500df…`](https://sepolia.basescan.org/tx/0x7500dfa2eec8d304f9f0cfbc0b49c6513c330f74ff7ab9c48454d76592a24598) | [`0x4111d6…`](https://lasna.reactscan.net/tx/0x4111d6ae5548e17a4198c4df4a4f339f8c46053d1cfd53f799f36a22df3b4385) (AutonomousExit) |
| market_maker_swap-3…24 | 22 labelled market-maker swaps | $10 each | first [`0x4a2927…`](https://sepolia.basescan.org/tx/0x4a2927d14fd0fe67bb597577b864b25a7b1ef7683f080095271f80452c9cadd3); all 22 in `deployments/scenarios.json` | — |
| history_replay-1 | scripted replay of 16 real Base mainnet bars (8 Nov 2026, 19:45–23:30 UTC), one per 120 s | 16 bars | first `setPrice` [`0x091dab…`](https://sepolia.basescan.org/tx/0x091dab187e18da838db7db49a86368781b493f19737d190467f882d95abefbac) | cycle 412 into LP [`0x21dd99…`](https://lasna.reactscan.net/tx/0x21dd996138b8c19b88a1a0e31413f9fbecdbe76e8a25f84b47b1df87c88341fe) / [`0xd6b3d5…`](https://sepolia.basescan.org/tx/0xd6b3d562c00889ec0500c030cf55ea8e906e659f45cad17faca220e725682781); cycle 419 back out [`0x598c28…`](https://lasna.reactscan.net/tx/0x598c28d60443c9a84f1215b891b598d8d51348c106f88794bdd0ccb050c257cd) / [`0x3e7b66…`](https://sepolia.basescan.org/tx/0x3e7b665708d5342a057cff21c2796555cc4b639a2743a403fd59a9786576fc3d) |

Why each exists:

- **The two $25,000 swaps and the 22 labelled $10 swaps** give the mock pool the flow the
  contract measures its fee edge from. Without them `feeEdgeMeasured()` is false and the
  economic veto correctly refuses to put a cent into liquidity; the smaller swaps also
  lower the measured volatility below the 1,200 bps exit so the veto can be reached on the
  fee edge. The fees are real on chain; the flow is scripted, and the backtest — not the
  live run — is the source of truth for what the strategy would earn on real flow.
- **The rejected proposal** is the guard made visible. It is a well-formed proposal for a
  cycle that was already over, and the contract refused it with `CYCLE_MISMATCH`.
- **The price shock** is what the autonomous exit reacts to. The contract's decision is
  real; the market move is not.
- **The history replay** answers "does it ever let the model in?". It replays a real
  calm-then-busy slice of Base mainnet ETH/USDC into the mock pool, with swaps sized so the
  pool pays the fee yield those bars actually paid. Cycle 412 measured that yield on chain
  and let the model in at the 40% ceiling; cycles 417–418 held; cycle 419 found the edge
  decayed and moved the vault back to 0%. The prices and fee yields are real history; the
  trades that carried them into the pool are the operator's, and the result is not a return.

**The shock is not a return.** The exit redeemed the LP position at the shocked price, so
the vault's reported value rose from $100,000.71 to $126,933.71. That $26,933 is a
scripted-shock artefact, not yield, and no performance claim in this repository uses it.
The dashboard carries the same label next to the same transaction.

---

## The backtest

The claim is that forecasting beats reacting. That is a testable claim, so it was tested
against real history: the Uniswap v3 ETH/USDC pool on Base mainnet
(`0xd0b53D9277642d899DF5C87A3966A349A798F224`, 5 bps fee tier), 7,822 bars of 15 minutes of
history. The network is fitted on the first 70% and scored on the last 30% — 2,259 rows it
never saw, 23.5 days — and every number below comes from that held-out run.

| Strategy | Total return | Max drawdown | Trades | Fees earned | Rebalance cost |
| --- | --- | --- | --- | --- | --- |
| **Helm (model + contract rules)** | **-4.96%** | -6.63% | 226 | $109 | $3,793 |
| Helm (model alone) | -4.10% | -7.15% | 111 | $140 | $1,029 |
| Best rate now | -25.66% | -25.70% | 438 | $275 | $18,863 |
| Static 50/50 | -6.68% | -8.42% | 0 | $181 | $0 |
| All lending | +0.19% | 0.00% | 0 | $0 | $0 |
| All LP | -13.56% | -16.91% | 0 | $363 | $0 |

**Helm beats "best rate now" by 20.70 points of total return.** That is the baseline the
brief names, and it is the one Helm is measured against: chasing the highest rate right now
is the thing people actually do, and it is expensive, because it trades 438 times and pays
$18,863 of costs to earn $166 more in fees than Helm does.

**Helm (model + contract rules)** is the deployed system: the model's allocation clipped to
the envelope the user signed, with the contract's own economic veto applied on top. The
model alone is shown next to it so the effect of that rule is visible rather than claimed —
and on this window the rule was **not** worth having: the model alone returned -4.10%, and
the model with the veto returned -4.96%. That is 0.86 points the other way, and there is a
section on it below rather than a footnote.

### The same model, window by window

One number for a twenty-day window says how Helm did in one market regime. The evaluation
region split into four consecutive, disjoint windows, scored with the same fitted model,
and every one of them out of sample:

| Window | Days | Price move | Helm | Helm (model alone) | Best rate now | Static 50/50 | All lending | All LP |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | 5.9 | -6.55% | -0.89% | -1.63% | -3.94% | -1.62% | +0.05% | -3.29% |
| 2 | 5.9 | -13.94% | -2.51% | -2.87% | -9.65% | -3.53% | +0.05% | -7.10% |
| 3 | 5.9 | -6.00% | -1.89% | -0.93% | -6.99% | -1.44% | +0.05% | -2.92% |
| 4 | 5.9 | -3.78% | -0.12% | +0.96% | -8.58% | -0.88% | +0.05% | -1.82% |

Helm beat `best rate now` in **4 of 4** windows, `all LP` in 4, `static 50/50` in 3 and
`all lending` in **0**. Every one of these four windows was a falling one.

### Where Helm loses

**Helm loses to "all lending" by 5.15 points.** That is in this README, in the dashboard and
in the generated report, not in a footnote.

The reason is the window: the price fell 25.65% over the evaluation window, from $2,226.25
to $1,655.11. A full-range liquidity position is worth `sqrt(P1 / P0)` of what it was worth
when it was opened, so that move alone is a -13.91% drag on a full-range position. Helm held
17.0% of the vault in liquidity on average, so the drag on the portfolio was roughly -2.4%,
and it earned $109 of fees against a $3,793 bill for rebalancing. A strategy that holds no
liquidity has no impermanent loss to suffer, and in a market that only goes one way, holding
nothing is hard to beat.

So Helm does not claim to beat doing nothing. It claims three narrower things, and the
report is in [`docs/BENCHMARK.md`](docs/BENCHMARK.md):

- It beats the baseline real users actually use, `best rate now`, by 20.70 points, in 4 of
  4 windows.
- It beats holding the liquidity position outright (-13.56%) and a fixed half-and-half
  (-6.68%) on the same window, with the same costs.
- It does **not** beat staying in lending through a bear market, and the contract's own
  economic veto did not fix that on this window.

### The veto did not pay for itself

This is the part of the build that was wrong the first time and is right now.

The contract's economic veto is the rule that sends the allocation to zero when the fee
yield the chain measured does not beat the lending rate by 50 bps. On the real pool used
here it would have fired in **53% of the evaluation window**: the measured fee yield was
below lending in 46% of the bars, and the median measured yield was 330 bps against a
300 bps lending rate.

It does what it says: it cut the average liquidity holding from 37.6% to 17.0% and saved
the impermanent loss that came with it. But it also doubled the number of trades, from 111
to 226, and paid $2,764 more in rebalancing costs than the model alone. The whipsaw cost
more than the exposure it avoided, so the net was **-0.86 points**: the model alone
returned -4.10%, the deployed system returned -4.96%. It helped in two of the four windows
and hurt in two.

That is a finding, not an excuse. The rule behaves exactly as written, and it is already
deployed and already firing on chain. The fix belongs on the contract — a veto that moves
the position has to pay for the move, so it needs hysteresis or a cost-aware threshold —
and it is the first thing to change before the next evaluation window.

One more thing the report is explicit about, because it is the kind of thing that is easy to
leave out: **the backtest does not simulate the volatility exit**, which is driven by
tick-level price observations that a fifteen-minute bar series does not reproduce, and
**the chain's fee estimator is measured swap by swap while the backtest measures it bar by
bar**. Both are named in `docs/BENCHMARK.md`, with what they would change.

Reproduce the whole thing against the snapshot the numbers came from — the live history
file keeps being synced by the agent, so the run has to be pinned:

```bash
bash scripts/reproduce-backtest.sh
```

That script extracts the snapshot from commit `905be61`, checks its sha256
(`95a990822282c84e2508c8d28e31daa0a6cdd579d4ae866b5c496e65f2920dfa`), re-runs the training
and the backtest, and compares the fresh metrics with the committed ones field by field. By
default it writes its outputs to a temporary directory and leaves the repository untouched;
`--write-repo` is the flag that would rewrite `agent/models/metrics.json` and
`docs/BENCHMARK.md`, and it never overwrites the committed model weights. A test in
the Python suite checks that the table above still matches `agent/models/metrics.json`, so
this README cannot drift away from the run it quotes.

---

## Architecture

```
                                 Reactive Lasna (5318007)            Base Sepolia (84532)
                                 ───────────────────────            ─────────────────────
  cron emitter ──every 1000──►   HelmReactive                         HelmVault
  blocks (~17 min)                ├─ opens a cycle                    ├─ holds the funds
                                  ├─ calls back ───────────────────►  ├─ reads its position
                                  ├─ reads the proposal ◄──────────   ├─ approves only the
                                  ├─ clamps to the envelope           │   lending pool and
                                  ├─ vetoes on its own fee edge       │   the LP pool
                                  ├─ exits on volatility              ├─ moves the position
                                  └─ grades the forecast              └─ emits Rebalanced
                                                                             ▲
                                                       the agent posts ──────┘
                                       ProposalPosted (raw split, no limits known)
```

**Reactive Lasna holds `HelmReactive`**, the enforcer. It subscribes to the cron emitter
and to the vault's `LimitsUpdated`, `ProposalPosted` and `Paused` events. On a trigger it
opens a cycle, requests a decision from the vault through the Reactive callback proxy, and
waits. When the proposal arrives it checks it — sender, cycle id, freshness, range, size,
the user's envelope, its own fee measurement, its own volatility measurement — and then
either asks the vault to move or explains why it did not.

**Base Sepolia holds `HelmVault`**, the only contract that holds or moves funds. It
accepts money-moving calls only from the Reactive callback proxy and from `HelmReactive`,
and only for a cycle id it has not spent. It pre-approves exactly two venues and nothing
else, so a compromised market contract cannot drain it.

**The agent** is a Python process. It listens for `DecisionRequested` on Base Sepolia,
loads the model, forecasts, posts `ProposalPosted`, and reconciles the verdict by reading
the reactive contract back. It holds no funds and it cannot call the vault's money
functions.

**The dashboard** is a Next.js app that reads both chains server-side, reads the agent's
ledger and the generated evidence file, and shows the verdict gauge — the model's ask, the
owner's limits and the contract's answer, with the part the contract cut hatched in amber —
for every cycle. It has a machine-readable twin at
`GET /proof.json`.

The full design, down to the field shapes and the reason the Reactive network is the right
tool for this job, is in [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md).

### The contract grades every forecast

The enforcer keeps the model's report card on chain. When a cycle opens, it grades the
forecast posted for the previous cycle and emits `ForecastGraded`; the snapshot in
[`docs/FORECAST-GRADING.md`](docs/FORECAST-GRADING.md) holds 141 forecasts graded on chain.
The running error the contract keeps is **not** a skill measure: it compares the model's
annualised forecast for the real Base mainnet pool with a per-step average of absolute
returns on the scripted Base Sepolia pool, which is two scales and two markets. The contract
is frozen, so `scripts/grade-forecasts.py` re-grades the 139 cycles whose next hour is known,
each against the next hour of the real pool, on the forecast's own scale, beside two
baselines that see only the same past bars. Mean absolute error in basis points, lower is better:

| Forecast | Model | Last value | EWMA (λ 0.94) |
| --- | --- | --- | --- |
| Next-hour volatility, annualised | 5993.0 | 7538.5 | 7546.3 |
| Next-hour fee yield, annualised | 2112.3 | 2645.7 | 2957.6 |

**Forecast skill: comparable to simple baselines on 139 live forecasts; the difference is not statistically significant.** The model's mean error is lower in all four comparisons, but
block-bootstrap 95% intervals cross zero and Diebold-Mariano p runs from 0.09 to 0.32
([`docs/FORECAST-SIGNIFICANCE.md`](docs/FORECAST-SIGNIFICANCE.md)). The absolute errors are large because one hour of
15-minute bars is a noisy target for every forecaster, the baselines included.

### Why Reactive, and not a cron job on a normal chain

Three things in this design need the Reactive network specifically:

- **The contract has to be woken by the chain and act without a transaction of its own.** A
  Reactive contract is called by the network when the event it subscribed to arrives, and
  the call is paid for in lREACT. A plain Solidity contract cannot watch anything.
- **The decision has to cross a chain boundary.** The model runs where it runs; the
  envelope and the money are on Base Sepolia; the trigger and the rules live on Lasna.
  The Reactive callback proxy is what makes the cross-chain call a single atomic step for
  the vault, with the reactive contract's address injected as the caller.
- **The rules have to run where nobody can edit them.** Once the envelope is on-chain, the
  check happens on-chain, and every decision is an event with a transaction hash. That is
  what turns "the AI respects your limits" into something a judge can read.

---

## Safety

The whole design assumes the model can be wrong, slow or compromised.

**The model cannot move money.** The agent key can post proposals and nothing else. It
holds no funds. The vault accepts calls only from the callback proxy and the enforcer.

**The envelope is the user's, and it cannot be widened by the model.** `setLimits` is
owner-only, the limits are mirrored onto the enforcer, and every proposal is clamped into
that range on-chain. The agent is never told where the limits are.

**The contract can de-risk without the model.** The volatility exit is measured on-chain
from the price path the contract observes itself. Above the user's exit level it pulls the
vault to zero liquidity — the only direction the contract may move on its own. Cycle 8 in
the table above is that rule firing.

**The contract can refuse to trade.** The economic veto compares the fee yield the chain
measured against the lending rate the chain measured. If liquidity provisioning does not
beat lending by the required margin, the vault is not put into liquidity at all. The
contract's own fee window starts at the first fee-paying swap, not at deployment, so an
unmeasured edge is treated as no edge.

**Stale, foreign and replayed proposals are refused.** A proposal from an address other
than the registered agent is rejected; a proposal for the wrong cycle is rejected; a
proposal older than the freshness window is rejected; a cycle id can only be spent once.

**The owner can stop everything.** The vault can be paused, which refuses every money-moving
call while the reactive contract keeps running. The owner can withdraw. The owner can
rotate the agent key.

**The LLM never decides an amount.** It writes the explanation shown next to a decision and
it can propose a limit envelope in plain English — but the envelope needs the user's
signature, and the allocation always comes from the neural network.

**What this does not do.** Helm runs on testnets: the lending pool and the liquidity
position are mocks, and no real money is involved. The code is unaudited. The model is
small and it loses to doing nothing in a falling market, as the backtest says plainly. The
model is trained on real Base mainnet history; the live pool has no organic traders, so the
flows the live run reacts to are scripted and are labelled as such in the scripted-scenarios
section above — everything after the market event (triggers, proposals, checks, callbacks,
rebalances, the exit) is live on testnet. The LLM explanation layer is paid per call
through Kite Passport; when a call fails or the allowance runs out, the agent writes a
deterministic template instead, and the ledger records which source wrote each one. In the
committed evidence snapshot, 52 of 174 answered cycles had an explanation from the language model.

---

## What's real vs simplified

| Part | Real | Simplified, and why |
| --- | --- | --- |
| Reactive enforcer | Deployed on Lasna; every trigger, check, clamp, veto and callback is an on-chain transaction | — |
| Vault and callbacks | Deployed on Base Sepolia; money-moving calls are accepted only from the Reactive callback proxy and the enforcer | Testnet funds; unaudited code, so no mainnet |
| Lending and liquidity positions | Real contracts the vault calls | Helm's own mock pools, not Aave or Uniswap |
| Market events on the live pool | Each one triggers the real loop | Scripted, labelled in [Scripted scenarios](#scripted-scenarios): the testnet pool has no organic traders |
| The model | A NumPy network trained on real Base mainnet ETH/USDC history, running in the agent every cycle | Small; loses to plain lending on the one falling-market window we could backtest |
| On-chain forecast grading | `ForecastGraded` runs live on every cycle | Its running error compares two scales and two markets, so the skill measure is the off-chain re-grade ([`docs/FORECAST-GRADING.md`](docs/FORECAST-GRADING.md)) |
| Plain-English explanations | Claude, paid per call through Kite Passport | Falls back to a deterministic template when the paid call fails or the allowance runs out; the ledger records which |
| Where the agent runs | A personal Windows laptop under WSL, as a systemd service; every cycle it answers is on chain | A host restart pauses it until someone logs in, and it has documented host gaps, mostly in the spans of cycles 196–299, 353–396, 413–416 and 450–530 ([`docs/UPTIME.md`](docs/UPTIME.md)). It answered 174 of 549 cycles over the whole run (32%); 14 of 14 since the host fix at cycle 537 (100%). Missed cycles are written off by the contract without moving funds. A production deployment would run the agent on a hosted VM |
| Setting the limits | Enforced by the contract | Set with `scripts/set-limits.sh`; there is no wallet flow in the dashboard |

## Tech stack

| Layer | Stack |
| --- | --- |
| Contracts | Solidity, Foundry, `reactive-lib-omni`; Reactive Lasna (5318007) and Base Sepolia (84532) |
| Agent | Python 3, NumPy (the network), systemd user service; Claude through Kite Passport for explanations only |
| Dashboard | Next.js on Node 24, viem, an in-process EVM for `/try`; deployed on Vercel |
| Evidence | `scripts/claims.py`, `scripts/collect-evidence.py`, `scripts/grade-forecasts.py`, `scripts/verify-deployment.sh` |

## How to run it

### Read the evidence without running anything

```bash
git clone https://github.com/Alpha-Hackathon-Grinding-Society/helm.git
cd helm
cat docs/CLAIMS.md     # every number Helm makes, generated from the artifacts
cat docs/EVIDENCE.md   # every cycle, every transaction hash, read off both chains
```

### Run it from a fresh clone

The gate and the test suites need three toolchains. Set them up once:

| Tool | Version | Used by |
| --- | --- | --- |
| [Foundry](https://getfoundry.sh) (`forge`, `cast`) | 1.9.0 | contract tests, bytecode check, every RPC read in the gate |
| [uv](https://docs.astral.sh/uv/) and Python | Python ≥ 3.11 | the agent, its tests, the gate's receipt and bytecode checks |
| Node.js | **24** (`.nvmrc`) | the dashboard. `npm test` runs TypeScript with Node's built-in type stripping; Ubuntu's packaged Node 22 is built without it and fails with `ERR_NO_TYPESCRIPT` |

```bash
git clone https://github.com/Alpha-Hackathon-Grinding-Society/helm.git && cd helm
(cd contracts && forge build)           # writes contracts/out, which the bytecode check compares
(cd agent && uv sync --extra dev)       # creates agent/.venv, which the gate and pytest use
(cd dashboard && npm ci)                # Node 24: nvm use, or any Node 24 binary on PATH
bash scripts/verify-deployment.sh       # 31 checks against the live deployment, exit 0
```

If a step is skipped, the gate stops before checking anything, names what is missing and
exits 2, so a setup gap cannot be mistaken for a deployment defect.

### Check the live deployment

```bash
bash scripts/verify-deployment.sh
```

Thirty-one checks: the addresses have code on the right chain, the enforcer points at the
right vault, pools and agent, the vault's envelope and the enforcer's envelope agree, the
enforcer's lending-rate mirror matches the pool it reads from, the deployed runtime is the
committed Foundry artifact byte for byte outside the immutable addresses the constructor
baked in, the vault can pay for its callbacks, the enforcer owes the Reactive network
nothing and has lREACT left, and the on-chain record holds the evidence this README points
at — including a decisive receipt re-read from the chain for every full cycle, with its
status and block checked. It exits non-zero if any of that is untrue.

### Run the tests

```bash
cd contracts && forge test     # 56 tests — the reactive rules and the vault's money paths
cd agent && .venv/bin/python -m pytest tests   # 185 tests — the model and the decoding
```

### Run the backtest

```bash
cd agent
python -m helm_agent.data --days 45 --out data/base_eth_usdc_15m.jsonl \
    --pool 0xd0b53D9277642d899DF5C87A3966A349A798F224 --bucket 900
python -m helm_agent.train --history data/base_eth_usdc_15m.jsonl --min-trade-bps 1000
```

### Run the agent against a deployment

```bash
cd agent
export HELM_AGENT_PRIVATE_KEY=...      # the agent key: proposals only, no funds
export HELM_RPC_URL=https://base-sepolia-rpc.publicnode.com
python -m helm_agent.cli --no-sync
```

The agent polls for `DecisionRequested`, answers with a raw split and reconciles the
verdict by reading the reactive contract back. `--no-llm` uses the deterministic
explanation only; `--llm-timeout` bounds how long the paid explanation may take before
the template is used instead.

### Re-run the uptime count against the chain

The answered shares in this README are from the committed ledger snapshot named next to them.
The live figure is on the dashboard's top banner, and anyone can recount it from the two
chains:

```bash
cd agent && uv sync --extra dev && cd ..
agent/.venv/bin/python scripts/collect-evidence.py   # reads Lasna and Base Sepolia from the deployment blocks; rewrites agent/ledger/chain-events.jsonl and docs/EVIDENCE.md
agent/.venv/bin/python scripts/uptime.py             # whole run, last 24 hours and post-fix shares; writes docs/UPTIME.json and docs/UPTIME.md
```

A cycle counts as answered only when the agent's `ProposalPosted` for it is on Base
Sepolia. With a committed snapshot present, `uptime.py` counts up to the snapshot's last
cycle so the figures match it; delete `agent/ledger/snapshots/snapshot.json` in your clone
to count up to the chain head. The operator's full refresh (snapshot, scan, collector,
uptime, registry, guard, tests, gate) is one command, run by hand:
`bash scripts/refresh-evidence.sh`.

### Run the dashboard

```bash
cd dashboard
npm install
npm run dev        # http://localhost:3000
```

The dashboard reads the chains server-side and the committed ledger from the repository, so
it needs no database and no API keys. `GET /proof.json` returns the same evidence as JSON
for anything that wants to check it programmatically.

### Deploy it yourself

```bash
bash scripts/deploy.sh          # markets, enforcer, vault, wiring, limits, funding
bash scripts/setup-vault.sh     # fund the vault, the market maker and the callback reserve
bash scripts/topup-lreact.sh    # keep the enforcer's lREACT reserve alive
```

`scripts/deploy.sh` needs a funded Sepolia key in `~/.helm/keys/addresses.txt` (outside the
working tree; override the directory with `HELM_KEYS`); the lREACT comes from the Reactive
faucet at 100 lREACT per ETH.

---

## Repository map

| Path | What is in it |
| --- | --- |
| `contracts/src/HelmReactive.sol` | the enforcer: triggers, clamp layers, veto, exit, fee window |
| `contracts/src/HelmVault.sol` | the vault: the only contract that holds or moves funds |
| `contracts/src/HelmTypes.sol` | the clamp bits and the limit struct |
| `contracts/test/` | Foundry tests for every reactive rule |
| `agent/helm_agent/model.py` | the neural network |
| `agent/helm_agent/policy.py` | the off-chain mirror of the contract's rules |
| `agent/helm_agent/listener.py` | the agent loop: listen, propose, reconcile |
| `agent/helm_agent/backtest.py` | the backtest and the baselines |
| `agent/helm_agent/replay.py` | the replay driver for the demo |
| `agent/ledger/` | the agent's own log and the chain-verified record |
| `dashboard/` | the Next.js dashboard and the proof endpoint |
| `scripts/` | deploy, verify, collect evidence, generate claims |
| `docs/` | the rules, the benchmark, the evidence, the claims, the architecture |

## Documentation

| Document | What it answers |
| --- | --- |
| [`docs/EVENT-RULES.md`](docs/EVENT-RULES.md) | the event's rules, rubric, gates and submission fields |
| [`JUDGES.md`](JUDGES.md) | the ten-minute judge path, criterion by criterion |
| [`docs/CLAIMS.md`](docs/CLAIMS.md) | every number Helm states, generated from the artifacts |
| [`docs/EVIDENCE.md`](docs/EVIDENCE.md) | every cycle and every transaction hash, read off both chains |
| [`docs/BENCHMARK.md`](docs/BENCHMARK.md) | the backtest in full, including where Helm loses |
| [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md) | how the system is put together |
| [`docs/SECURITY.md`](docs/SECURITY.md) | what the contracts enforce, what they trust, and the limits |
| [`docs/DEPLOYMENTS.md`](docs/DEPLOYMENTS.md) | where everything is deployed and how to check it |
| [`docs/COMPETITIVE-SCAN.md`](docs/COMPETITIVE-SCAN.md) | the field Helm is in and the axis it takes |
| [`docs/DEMO-SCRIPT.md`](docs/DEMO-SCRIPT.md) | the three-minute video, shot by shot |
| [`docs/SUBMISSION.md`](docs/SUBMISSION.md) | the text that goes into the submission form |
| [`docs/SCORING.md`](docs/SCORING.md) | Helm's own score against the rubric, with the evidence |

## License

MIT, see [`LICENSE`](LICENSE).
