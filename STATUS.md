# Helm — build status

Last updated: 2026-11-28 (Step 4 complete)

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
| 5 | Keys: C10 (new v2 deployer/agent) | **next** | — | — |
| 6 | Redeploy v2 (vault, enforcer, Lasna reactive) | todo | — | — |
| 7 | Restart agent + watchdog against v2 | todo | — | target ≥24 h continuous, 72 h if clock allows |
| 8 | Honesty: C9, H10–H12, evidence at HEAD | todo | — | — |
| 9 | Dashboard: stale/scripted labels, one source of truth | todo | — | — |
| 10 | Backtest: all four strategies, honest comparison | todo | — | — |
| 11 | Remaining Medium/Low audit items | todo | — | — |

## Test counts

- Python (`agent/`): **56 passed** (`pytest tests`, 2026-11-28).
- Foundry (`contracts/`): **54 passed** (`forge test`, 2026-11-28).

## Agent

- Not running. The v1 agent died before this session; its ledger ends 2026-11-16.
- History sync restarted at 2026-11-28: PID `6318`, log
  `/tmp/opencode/history-sync-2.log`. The first attempt (PID 3461) was killed
  before it wrote; the cache still ends 2026-11-16 and is being brought to today
  before v2 starts.
- v2 agent starts in Step 7; uptime clock starts then.

## Live deployment (v1 — historical, will stay documented as v1)

- Vault (Base Sepolia): `0x9ED8FAD6627B89104b5a5C2C31334168Ce73EB77`
- Enforcer (Reactive Lasna): `0xf24f1d13F995a2368015868048F791426AfeD39C`
- LP pool: `0xa2e8273C708C77faFb13867e2406AF87Ee13A12a`
- Lending pool: `0x49e57e791A9dd7b12F74c6767A8845156Fa0c1ed`
- Token: `0x51555FB414931F12Dc5d14E4cF02d09E7e663730`
- Callback proxy: `0x476F44b11F5C942c58f4c8E3d0300E5710743585`
- Live enforcer state at audit: cycle 1019, pending 1019, mirror LP 0,
  lastExecuted 37, graded 171. Vault total `126,853.75` is a scripted 18,000 bps
  mock shock payout, not yield.

## Balances before v2 (2026-11-28)

- Old deployer Base Sepolia: `0.095556621210879551 ETH`
- Old deployer Lasna: `2.7944065 lREACT`
- Old deployer Ethereum Sepolia: `0.000999745717279204 ETH`
- Old agent Base Sepolia: `0.173969533578299597 ETH`

The v2 deployer/agent keys will be funded by transfers from these keys. No gated
faucet will be used.

## Judge

- No judge run yet. First run after Step 3, second after Step 8, final before
  submission. Report goes to `docs/judge-report.md`.

## Next action

Step 5: move `deploy-keys/` out of the working tree to `~/.helm/keys`, generate
fresh v2 deployer and agent keys, fund them from the old keys, and publish the new
public addresses. Then Step 6 (v2 redeploy). Judge run #1 is due now that Step 3
is in.

## Blockers

- None. Funding is available; the history sync is running; no faucet is needed.
