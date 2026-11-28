# Helm — build status

Last updated: 2026-11-28 03:25 UTC (Steps 5, 6, 7 complete)

Deadline: **2026-12-05 20:00 UTC / 21:00 WAT**. Planned submission: **2026-12-04**.
Event: Reactive Omni Buildathon, "Reactive Meets AI". Judged on Execution, Integration,
Usefulness, Craft (1–5 each, equal weight).

## Steps

| # | Step | State | Commit | Evidence |
| --- | --- | --- | --- | --- |
| 0 | Environment, audit, current live state | done | — | forge 1.9.0, pytest 9.2.0, Python 3.14.4, Node 24.22.2 |
| 1 | Agent + data: C6, C7, H8, H9 | done | `5ba22d2` | 56 Python tests; receipt/retry/freshness/live-state regressions |
| 2 | Vault math: C1–C4, H1–H3, H6 | done | `73392dd` | 46 Foundry tests; 7 new tests fail on HEAD and pass now |
| 3 | Enforcer mirror: C5, H5 (+H4) | done | `5f7ee0b` | 51 Foundry tests; 3 behavior-only tests fail on HEAD and pass now |
| 4 | Mock lending interest: C8 | done | `b3aa7f2` | 54 Foundry tests; both interest tests fail on HEAD and pass now |
| 5 | Keys: C10 (new v2 deployer/agent) | done | `754815f` | key store at `~/.helm/keys`; nothing secret in the tree |
| 6 | Redeploy v2 (vault, enforcer, Lasna reactive) | done | `fd79915`, this commit | 21/21 chain checks in `scripts/verify-deployment.sh` |
| 7 | Restart agent + watchdog against v2 | done | `6fafcc6`, this commit | agent PID 29805 under supervisor 29794, up since 03:18:05 UTC |
| 8 | Honesty: C9, H10–H12, evidence at HEAD | **next** | — | — |
| 9 | Dashboard: stale/scripted labels, one source of truth | todo | — | — |
| 10 | Backtest: all four strategies, honest comparison | todo | — | — |
| 11 | Remaining Medium/Low audit items | todo | — | — |

## Test counts

- Python (`agent/`): **56 passed** (`pytest tests`, 2026-11-28).
- Foundry (`contracts/`): **55 passed** (`forge test`, 2026-11-28) — 20 `HelmVaultTest`,
  35 `HelmReactiveTest`.

## Agent

- Running: PID **29805**, supervisor PID **29794**, started **2026-11-28 03:18:05 UTC**.
  `scripts/run-agent.sh` restarts it on crash; `agent/logs/agent.log` and
  `agent/logs/watchdog.log` are the two logs a judge can read.
- Ledger: `agent/ledger/cycles-v2.jsonl` (fresh for this deployment).
- Uptime clock starts at 03:18:05 UTC. Target ≥24 h continuous cycles, 72 h if the clock
  allows (it does: the deadline is 6+ days away).
- The history cache is live-synced in the background: 7,805 bars, newest 2026-11-28 02:45 UTC.

## Live deployment (v2 — current)

Base Sepolia (84532):

- Vault: `0x4211cCccaC705Cb185B19669D626Fd2f93122E98` (created block 64,567,757)
- Token: `0x741C2e0bF2C2B995e30Fe0DC9bDa95894a1922A4` (block 64,567,664)
- LP pool: `0x18191E5e0Ec17F02cAb661B988Ca18B87423A832` (block 64,567,684)
- Lending pool: `0x7567278Bdd40d967991e02464409407c1E8E2caf` (block 64,567,701)
- Callback proxy: `0x476F44b11F5C942c58f4c8E3d0300E5710743585`

Reactive Lasna (5318007):

- Enforcer: `0xcc7F393dB71703D3E1124863fC57C9445F0De211` (created block 9,425,109)
- Cron topic: `0xe20b31294d84c3661ddc8f423abb9c70310d0cf172aa2714ead78029b325e3f4`
  (every 1,000 blocks ≈ 17 min)
- lREACT reserve: **15.437 lREACT**, no debt, `reserveCallsRemaining()` ≈ 1,187 calls.
  Measured burn is ~0.024 lREACT per network call and ~2 calls per cycle, so the reserve is
  ≈ 320 cycles ≈ 3.8 days at the current cadence. The contract's own estimate is optimistic
  because it assumes 0.013 lREACT per call; the measured rate is the one to plan with.

Vault state at deployment: 100,000 USD deposited, 0 LP, 0.005 ETH callback reserve,
callback debt 0. Pool seeded with 10,000,000 USD of market-maker liquidity.

### v1 and the superseded v2 attempt

- **v1** (historical, labelled v1): `deployments/base-sepolia-v1.json`. Vault
  `0x9ED8FAD6627B89104b5a5C2C31334168Ce73EB77`, enforcer
  `0xf24f1d13F995a2368015868048F791426AfeD39C`. Its $126,853.75 was a scripted 18,000 bps
  mock-shock payout, not yield.
- **v2 attempt 1** (superseded): `deployments/base-sepolia-v2a.json`. Deployed 02:13 UTC,
  answered 3 cycles, then replaced because the enforcer had been deployed *before* the
  `ProposalClamped` event existed (commit `a7a7c17`), so its clamp evidence could only be
  read by decoding a bitmask. Its 5.67 lREACT reserve was recovered and moved to the live
  enforcer. Its ledger is `agent/ledger/cycles-v2a.jsonl`.
- Two stray `MockERC20` contracts exist from the failed first re-deploy and from inspecting
  Foundry's JSON output: `0xc192c4e297F31F6fF139D73F6bad66D1813d9Ad0` and
  `0xa898BA0C2fd400Ad9303870376C921321D3dcd69`. No supply, no roles, unused. They are left
  on chain rather than hidden.

## Balances (2026-11-28 03:25 UTC)

- New deployer (`0x2B60BeD9D2a873813e5b334ecD8AAe10ac443De4`): 0.01283 ETH (Base Sepolia),
  0.546 lREACT (Lasna)
- New agent (`0x994E360C9bd0863Ef17Bc5Fd23e7dEa1284Da682`): 0.00999 ETH (Base Sepolia)
- Old deployer / old agent: 0.00055 / 0.00097 ETH, retired.

## Judge

- Run #1 launched after Step 3 (session `ses_de0118499ffe3e7k5TnLnjWMyc`), result pending.
- Run #2 after Step 8, final run before submission. Report goes to `docs/judge-report.md`.

## Next action

Step 8: C9 (label the scripted 18,000 bps shock everywhere), H10 (claims read the compiler
from the artifact), H11 (evidence scan starts at the deployment blocks recorded in
`deployments/base-sepolia.json` and fails if the first deposit or cycle is missing),
H12 (`verify-deployment.sh` checks liveness from the chain, not from a committed file),
then regenerate `docs/EVIDENCE.md` and `docs/CLAIMS.md` from the live chain.

## Blockers

- None. The Reactive lREACT faucet on Base Sepolia (`0x2afaFD29…5967`, 1 Base ETH → 100
  lREACT) is open and was used for 9 lREACT; the A2AWire Base ETH faucet was not needed
  and not used in this session.
- Watch item (not a blocker): the enforcer's lREACT runway is ~3.8 days at the current
  cadence. If it runs low before Dec 4, either buy more lREACT with the remaining Base ETH
  or switch the cron topic to the every-10,000-block cadence, which stretches the same
  fuel by ~16× at the cost of one cycle every 2.8 hours. Both are ordinary owner calls;
  neither needs a redeploy.
