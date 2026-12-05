# Security notes

This is a testnet artefact. It holds mock
assets, it has not been audited, and it should not be used with real money. What follows
is what the code actually enforces, what it trusts, and where those choices would have to
change before any of it touched a real balance.

## What the contracts enforce

| Rule | Where | Why it matters |
| --- | --- | --- |
| Only the Reactive system contract can call `react()` | `HelmReactive.react` (`onlySystem`) | A stranger cannot make the enforcer open a cycle, judge a proposal or move the vault. |
| Only the registered agent can post a proposal | `HelmVault.postProposal` (`msg.sender != agent`) | The model's input channel is authenticated. A stranger cannot propose. |
| A callback reaches the vault through the pinned proxy only when the proxy injects the enforcer's address; the only other caller accepted is the enforcer's own address, called directly | `HelmVault.onlyReactive` | Any other caller is rejected. On Base Sepolia the enforcer's address holds the superseded v2a vault (`deployments/base-sepolia-v2a.json`), so the direct path is the Reactive library's same-address case, not a second operator. |
| The vault accepts a decision only for a cycle newer than the last one it requested | `HelmVault.requestDecision` / `rebalance` (`StaleCycle`) | A replayed or out-of-order callback cannot move the position twice. |
| The enforcer judges a proposal only while that cycle is the pending one | `HelmReactive._rejectReason` (`CYCLE_MISMATCH`) | A proposal for an old or future cycle is refused. |
| The enforcer refuses replays, stale proposals and out-of-range input | `_rejectReason` (`REPLAY`, `STALE`, `BAD_INPUT`) | A proposal cannot be re-used, and the freshness window bounds how old a forecast may be. |
| The envelope is enforced on chain, not by the agent | `HelmReactive` layers 1–3 | LP share and range are clamped to the owner's limits; volatility forces LP to zero; a fee edge below the threshold vetoes LP. |
| The mirror moves only after the vault confirms | `PositionSynced` → `_onPosition` | The enforcer never believes in a position that the callback failed to take. |
| A failed callback is retried at most three times, then written off loudly | `_onCron` → `ExecutionUnresolved` | A permanently failing callback cannot freeze the loop for ever, and the failure is an event, not a silent gap. |

## What it trusts

- **The Reactive network.** `react()` is trusted to be called only by the system contract,
  and the callback proxy is trusted to deliver the enforcer's address. Both are platform
  assumptions, not properties this repository can prove.
- **The agent key.** The agent can post proposals, but it cannot move funds: every proposal
  goes through the enforcer, and the vault only executes what the enforcer sends. A stolen
  agent key can waste cycles and gas; it cannot exceed the envelope.
- **The owner key.** The owner sets the limits, registers the agent, pauses the vault,
  tunes the economic parameters and can withdraw the lREACT reserve. This is a single key
  on a testnet. Before mainnet it would be a multisig with a timelock, and the limits would
  be immutable for the life of a vault or changed only through a delay.
- **The price it reads.** The enforcer's volatility estimate and the fee edge come from the
  pool's own state. A spot price is manipulable; the scripted price shock is a demonstration
  of exactly that. On a real venue this needs a TWAP or an external oracle with its own
  manipulation cost.

## Known limits

- **The venues are mocks.** `MockEthUsdcPool` and `MockLendingPool` are written for this
  build. The price history the model trains on is real Base mainnet Uniswap v3 data; the
  execution venue is not. A real deployment would need audited venue adapters.
- **No audit.** The Foundry suite covers the money paths and the reactive rules, including a
  fuzz test over the clamp, but a test suite is not an audit.
- **Not reorg-aware.** The agent waits for a receipt and reads the vault's confirmation, but
  it does not require a confirmation depth. On Base Sepolia that is acceptable; on a chain
  with deeper reorgs it would need N confirmations before a cycle is treated as final.
- **The lREACT reserve is finite.** When it runs out the network stops calling the contract;
  the vault simply stops being asked and the funds stay where they are. The reserve is
  reported by `reserveCallsRemaining()` and the operational lever is the cron cadence.
- **The mock lending market uses a global interest index.** Interest accrues uniformly for
  every depositor. That is enough to make the lending leg real inside the demo; it is not a
  lending market.
- **The enforcer's mirror is eventually consistent.** It follows the vault's
  `PositionSynced`, so there is a window in which the vault has moved and the enforcer's
  mirror has not caught up. The mirror is not used to price anything in that window.

## Reporting

This is a testnet project with no bug bounty and no production deployment. If you find a
problem, open an issue on the repository; the evidence and the code are meant to be read.
