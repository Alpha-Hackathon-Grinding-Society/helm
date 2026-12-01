# Helm deployment record

This is the judge-facing record of Helm's live testnet deployment.
Every address below is a testnet address and must be read with its network name.
The canonical deployment record is `deployments/base-sepolia.json`.
The generated claims and evidence are in `docs/CLAIMS.md` and `docs/EVIDENCE.md`.

The current deployment is **v2**, live since 2026-11-28.
The previous deployment, **v1**, is kept as history in `deployments/base-sepolia-v1.json`
and is labelled v1 everywhere; its addresses must not be confused with the live ones.

## 1. What is deployed where

| Contract | Network | Chain ID | Address | Explorer | What it does |
| --- | --- | --- | --- | --- | --- |
| `HelmReactive` | Reactive Lasna | 5318007 | `0xcc7F393dB71703D3E1124863fC57C9445F0De211` | [Reactscan](https://lasna.reactscan.net/address/0xcc7F393dB71703D3E1124863fC57C9445F0De211) | Opens decision cycles, receives cross-chain events, judges proposals and requests the permitted allocation. |
| `HelmVault` | Base Sepolia | 84532 | `0x4211cCccaC705Cb185B19669D626Fd2f93122E98` | [BaseScan](https://sepolia.basescan.org/address/0x4211cCccaC705Cb185B19669D626Fd2f93122E98) | Holds the test funds and approved limits, and is the only Helm contract that can move the position. |
| Mock USD token (`MockERC20`) | Base Sepolia | 84532 | `0x741C2e0bF2C2B995e30Fe0DC9bDa95894a1922A4` | [BaseScan](https://sepolia.basescan.org/address/0x741C2e0bF2C2B995e30Fe0DC9bDa95894a1922A4) | Test-only asset minted into the vault and market mocks. |
| Mock LP pool (`MockEthUsdcPool`) | Base Sepolia | 84532 | `0x18191E5e0Ec17F02cAb661B988Ca18B87423A832` | [BaseScan](https://sepolia.basescan.org/address/0x18191E5e0Ec17F02cAb661B988Ca18B87423A832) | Test-only liquidity venue used by the vault. |
| Mock lending pool (`MockLendingPool`) | Base Sepolia | 84532 | `0x7567278Bdd40d967991e02464409407c1E8E2caf` | [BaseScan](https://sepolia.basescan.org/address/0x7567278Bdd40d967991e02464409407c1E8E2caf) | Test-only lending venue used by the vault. |
| Reactive callback proxy | Base Sepolia | 84532 | `0x476F44b11F5C942c58f4c8E3d0300E5710743585` | [BaseScan](https://sepolia.basescan.org/address/0x476F44b11F5C942c58f4c8E3d0300E5710743585) | Reactive's cross-chain callback proxy; the vault accepts callbacks from this pinned address. |

The registered Helm agent is an externally owned account, not a contract.
Its address on Base Sepolia is `0x994E360C9bd0863Ef17Bc5Fd23e7dEa1284Da682`.
That account may post proposals on Base Sepolia but has no authority to move funds.

## 2. The wiring

The `HelmReactive` contract on Reactive Lasna points at:

- the `HelmVault` on Base Sepolia, at `0x4211cCccaC705Cb185B19669D626Fd2f93122E98`;
- the mock LP pool on Base Sepolia, at `0x18191E5e0Ec17F02cAb661B988Ca18B87423A832`;
- the mock lending pool on Base Sepolia, at `0x7567278Bdd40d967991e02464409407c1E8E2caf`; and
- the registered agent on Base Sepolia, at `0x994E360C9bd0863Ef17Bc5Fd23e7dEa1284Da682`.

The enforcer subscribes to the pools' swap, fee and rate events and to the vault's proposal,
limits, pause, agent and position-sync events.
Those subscriptions are pinned to the exact Base Sepolia addresses above.

The `HelmVault` on Base Sepolia pins two callers at construction:

- the Reactive callback proxy on Base Sepolia, at `0x476F44b11F5C942c58f4c8E3d0300E5710743585`; and
- the `HelmReactive` enforcer on Reactive Lasna, at `0xcc7F393dB71703D3E1124863fC57C9445F0De211`.

For a proxied callback, the proxy injects the calling enforcer's address as the first argument.
The vault accepts a callback from the pinned proxy or a direct call from the pinned enforcer, and nothing else.
The model and the agent key therefore never receive authority to move the vault's funds.

The risk envelope is stored by the owner on the `HelmVault` on Base Sepolia.
The vault emits `LimitsUpdated`, and `HelmReactive` on Reactive Lasna mirrors that envelope from the event.
The deployed values are:

| Limit | Stored and mirrored value |
| --- | --- |
| LP share minimum | 0 bps |
| LP share maximum | 4000 bps |
| Range-width minimum | 500 bps |
| Range-width maximum | 4000 bps |
| Cooldown | 20 s |
| Volatility exit level | 1200 bps |
| Minimum trade | 1000 bps |
| Freshness window | 600 s |

The enforcer on Reactive Lasna is subscribed to the cron topic for every 1,000 Lasna blocks
(`0xe20b31294d84c3661ddc8f423abb9c70310d0cf172aa2714ead78029b325e3f4`, about one cycle every
17 minutes), plus the vault's `ProposalPosted`, `LimitsUpdated`, `Paused`, `AgentChanged` and
`PositionSynced` events and the LP pool's `Swap` / `FeeRateUpdated` and the lending pool's
`RateUpdated` events.
The agent listens for the vault's `DecisionRequested` event on Base Sepolia and answers with a proposal event.
Only then can the enforcer on Reactive Lasna judge and enforce the proposal.

## 3. How to verify it yourself

Run this command from the repository root:

```bash
bash scripts/verify-deployment.sh
```

The verifier reads the two chains and the committed deployment artefacts.
It does not send a transaction.
It exits non-zero if any check fails.

| Check group | What it proves |
| --- | --- |
| Addresses | The enforcer on Reactive Lasna and the vault, token and both pools on Base Sepolia have contract code at the recorded addresses. |
| Wiring | The enforcer on Reactive Lasna points at the recorded vault, LP pool, lending pool and agent on Base Sepolia. |
| Risk envelope | The enforcer on Reactive Lasna has an envelope, and its on-chain values match the envelope recorded for the Base Sepolia vault. |
| Bytecode | The runtime code on each chain matches the committed Foundry artefact byte for byte outside the immutable addresses baked in at construction. |
| Callback funding | The vault on Base Sepolia has no callback debt and enough Base Sepolia ETH to receive callbacks; the agent also has Base Sepolia ETH to post proposals. |
| Reactive continuity | The enforcer on Reactive Lasna has a healthy lREACT reserve, owes the Reactive network nothing, has been called by the network and is subscribed to the recorded cron topic. |
| Evidence record | The generated ledger contains at least ten full cycles, a clamped proposal, an economic veto, a refused proposal, a rebalance that moved funds and an autonomous exit. |

`docs/CLAIMS.md` gives the checked test totals, and `docs/EVIDENCE.md` gives the generated cycle and latency tables.

## 4. One complete cycle, leg by leg

Cycle 7 is a complete cycle that ended in a rebalance which moved funds.
It is present in `agent/ledger/chain-events.jsonl` and in `docs/EVIDENCE.md`.
Both files are written from the same pass of `scripts/collect-evidence.py`, which reads the events directly from Reactive Lasna and Base Sepolia.

| Leg | Network | Transaction hash | Observed result |
| --- | --- | --- | --- |
| Cycle opened | Reactive Lasna | [`0xf8548d12fa49e91c15056bac9ddf7d582eeab736246379e4fca2f02ee7376f68`](https://lasna.reactscan.net/tx/0xf8548d12fa49e91c15056bac9ddf7d582eeab736246379e4fca2f02ee7376f68) | The enforcer opened cycle 7 and asked the vault for a decision. |
| Vault asked | Base Sepolia | [`0x0fc56e632164a1d7941c179e3d33d4ed16e07037a29cee4b0aebb60b62d4481c`](https://sepolia.basescan.org/tx/0x0fc56e632164a1d7941c179e3d33d4ed16e07037a29cee4b0aebb60b62d4481c) | The vault on Base Sepolia emitted `DecisionRequested` for cycle 7. |
| Agent proposal | Base Sepolia | [`0xd86e97d01c716e33d2f193779cc7e2324f659f3fae81f40448aba21a0e5a468c`](https://sepolia.basescan.org/tx/0xd86e97d01c716e33d2f193779cc7e2324f659f3fae81f40448aba21a0e5a468c) | The registered agent proposed 9669 bps in LP with a 4000 bps range. |
| Proposal judged | Reactive Lasna | [`0x0ed24a17a6f20cecf751913755d6aa5b9f0cb0a37c3fb66c3c86f7aaa625cd5f`](https://lasna.reactscan.net/tx/0x0ed24a17a6f20cecf751913755d6aa5b9f0cb0a37c3fb66c3c86f7aaa625cd5f) | The enforcer emitted `ProposalClamped`: the LP share went from 9669 bps to 4000 bps with `LP_ABOVE_MAX`, and it requested the change. |
| Funds moved | Base Sepolia | [`0xca0880155d019e507a8839536fa67535c0541db91cfab603b71a787a3b46d0ff`](https://sepolia.basescan.org/tx/0xca0880155d019e507a8839536fa67535c0541db91cfab603b71a787a3b46d0ff) | The vault opened a 4000 bps LP request; the mock pool booked 3999 bps after integer rounding. |

For this cycle, the recorded open-to-proposal latency was 14.7 s and open-to-enforced was 18.0 s.

### Finding the event by hand

The explorer on Reactive Lasna (Reactscan) does not know this contract's ABI, so it prints
the **topic0** of the logs the enforcer emitted instead of their names. A log is identified
by `keccak256` of the event signature the contract declared, so the name can be recovered
from the topic in two ways.

The transaction above carries this log, emitted by the enforcer at `0xcc7F393d…De211`:

| Event the contract declares | topic0 of the log in the transaction |
| --- | --- |
| `ProposalClamped(uint256,uint256,uint256,uint8)` | `0xf98f1b25a566c31c4bf111456d8ecc7553b83ece41c7d259dee45cb3fea4fb70` |
| `ProposalEvaluated(uint256,uint256,uint256,uint256,uint256,uint8,uint256)` | `0xbf74832b26a68f7e3b9ed9c7eed420fe5a97b4782415532fb628573f6e725233` |
| `RebalanceRequested(uint256,uint256,uint256,uint8,uint8,uint256)` | `0x45f7c045308995130a335fc922bb236e82c3a19531984901a25ede10e2c67920` |
| `ProposalRejected(uint256,uint8,address)` | `0xa1f0ce68671237f5a5b62b47bbf84e8a634c6a126041bf4949675548515d41b0` |

Two ways to check a row:

1. Open the transaction and find the log whose `TOPICS → 0` is that value. The enforcer
   emitted it; the `CallbackRequest` log that follows is the cross-chain call it caused.
2. Compute it: `keccak256("ProposalClamped(uint256,uint256,uint256,uint8)")` is that
   topic. The repository checks the same equality in
   `agent/tests/test_event_topics.py`, and the dashboard prints the topic next to the
   event name on every cycle card.

The dashboard's cycle card names the event only when the topic the chain published is the
one the declared signature hashes to, so the label cannot drift from the chain.

## 5. Two other evidence cases

### A proposal refused before execution

Cycle 19's proposal reached the contract 627893 ms after the cycle opened, and the freshness
window is 600 s.
The enforcer refused it with `STALE` in
[`0x742e4e01c922d498e4a8cc9a774583f4a9a5cb5b5b86c4444e273f8db9033fe2`](https://lasna.reactscan.net/tx/0x742e4e01c922d498e4a8cc9a774583f4a9a5cb5b5b86c4444e273f8db9033fe2)
on Reactive Lasna, and no funds moved.

The earlier scripted refusal is also on chain: a second, operator-posted proposal for the
already-spent cycle 5 was refused with `CYCLE_MISMATCH` in
[`0xfd23438fdd75877a31cfb49007413aea0a6852367b5a21b5827f53640d50b711`](https://lasna.reactscan.net/tx/0xfd23438fdd75877a31cfb49007413aea0a6852367b5a21b5827f53640d50b711).
The agent's own proposal for cycle 5 was judged normally.

### The contract acting with no proposal

Cycle 8 has no proposal and no posted allocation.
After observing 9012 bps of volatility, above the approved 1200 bps exit level, the enforcer on Reactive Lasna forced the LP share to zero by itself.
The autonomous-exit transaction is [`0x4111d6ae5548e17a4198c4df4a4f339f8c46053d1cfd53f799f36a22df3b4385`](https://lasna.reactscan.net/tx/0x4111d6ae5548e17a4198c4df4a4f339f8c46053d1cfd53f799f36a22df3b4385) on Reactive Lasna.
The resulting vault action on Base Sepolia is [`0x8256bc064ca65f6adc98dcdae544e18b611772cba42ec72cac8de81f1f9d24e9`](https://sepolia.basescan.org/tx/0x8256bc064ca65f6adc98dcdae544e18b611772cba42ec72cac8de81f1f9d24e9).

## 6. Funding and running costs

lREACT is fuel for the Reactive network, not a deposit into the vault.
The measured charge is 0.0125 lREACT per reactive call, and the contract budgets 0.013 so
its own runway estimate is never optimistic.
The enforcer on Reactive Lasna keeps an lREACT reserve because the network consumes that
balance on each call.
`reserveHealthy()` reports whether the reserve is above the floor, and `reserveCallsRemaining()`
estimates the calls left from the balance and the per-call estimate.
If the reserve runs out, the Reactive network stops calling the enforcer, so reserve health
and network debt are checked by the live verifier on every run.

Measured from the receipts: a rebalance costs 429,526 gas (about 0.0000026 ETH at the
recorded gas price) and an autonomous exit costs 258,096 gas (about 0.0000015 ETH).
The callback gas limit is 2,000,000.
The Reactive faucet conversion is 1 Base Sepolia ETH for 100 lREACT.
Base Sepolia ETH pays for the Reactive callback and for the agent's proposal transactions.
Anthropic explanation calls, when enabled, are paid from the owner's Kite Passport allowance
rather than from the vault.

The lending pool and LP position are Helm's own mocks on Base Sepolia.
The vault contains test tokens only.
No real money is deposited, lent or moved by this deployment, and the test tokens have no monetary value.

## 7. Re-deploying

`scripts/deploy.sh` sends transactions, so use only a dedicated testnet key.
It needs Foundry and `cast`, Python, access to Reactive Lasna and Base Sepolia, and Base Sepolia ETH.
It also needs `~/.helm/keys/addresses.txt` (outside the working tree; set `HELM_KEYS` to
override the directory) with `DEPLOYER_PRIVATE_KEY`, `DEPLOYER_ADDRESS` and `AGENT_ADDRESS`.
Unless `--skip-lreact` is passed, it uses Ethereum Sepolia ETH to obtain lREACT for the enforcer on Reactive Lasna.

The one-command flow is:

```bash
bash scripts/deploy.sh
```

That command:

- deploys the mock token and both mock markets on Base Sepolia;
- deploys `HelmReactive` on Reactive Lasna and `HelmVault` on Base Sepolia;
- wires the enforcer to the vault and pools, registers the agent and stores the risk envelope;
- writes the new `deployments/base-sepolia.json`; and
- calls `scripts/setup-vault.sh` to fund the test vault, markets, agent and callback reserve.

To fund or inspect an existing deployment without redeploying the contracts, run:

```bash
bash scripts/setup-vault.sh
```

`setup-vault.sh` reads `deployments/base-sepolia.json`, so it follows the most recent deployment record.
It needs the same deployment keys and Base Sepolia ETH.
Its steps are idempotent or additive: it reserves Base Sepolia ETH for callbacks, mints and deposits mock USD, seeds the mock market, funds the agent and settles callback debt.

After either flow, run the read-only check again:

```bash
bash scripts/verify-deployment.sh
```
