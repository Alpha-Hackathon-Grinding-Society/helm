# Independent judge report — Helm

**Event:** Reactive Omni Buildathon
**Entry:** [Alpha-Hackathon-Grinding-Society/helm](https://github.com/Alpha-Hackathon-Grinding-Society/helm)
**Judged revision:** `81802edbc2bdaaf486807e11bf0734e9f90914b4` — `HEAD` and `main` both resolve to this commit, and the repository is public.
**README at revision:** SHA-256 `aa90a343c50ec07529fe641ebc497784a69a060fb7159312a8a2a6a9575dbb36` (raw URL returned 200, 39,275 bytes).
**Live entry:** <https://helm-dashboard-six.vercel.app>
**Audit window:** 2026-12-02, approximately 08:00–09:00 UTC. Read-only: no code, deployment, or repository state was changed. This report is the only write.

## Score

| Criterion | Weight | Score (1–5) | Basis |
| --- | ---: | ---: | --- |
| Execution | 25% | **5** | Every runtime and evidence path I ran passed: 56 Foundry tests, 117 Python tests, 33 dashboard tests, the 31-check deployment gate, 73/73 receipt re-reads, bytecode comparison and the full backtest reproduction. |
| Integration | 25% | **5** | Reactive Lasna is the decision layer, not a pass-through. The system has run 322 cycles; 73 were judged, 69 clamped, 14 vetoed, 5 refused, 2 rebalances and 1 autonomous exit. I fetched four decisive receipts independently. |
| Usefulness | 25% | **3** | A real and timely guardrail pattern, but the demonstration is testnet-only with a scripted market, the vault is 0% LP, the measured fee APR is 0, and the strategy loses 4.96% out of sample. It proves a mechanism, not an investable product. |
| Craft | 25% | **3** | Strong dashboard, video, generated claims registry and evidence discipline — undermined by stale test counts in the primary judge documents, a claims guard that reports success while missing them, and a live freshness sentence that misstates the agent. |
| **Total** | **100%** | **16/20** | **80%** |

The four criteria are weighted equally, as specified for this audit. The score is a judgment about this revision and this deployment, not a prediction of the event result.

## What I checked

| # | Check | Method | Result |
| ---: | --- | --- | --- |
| 1 | Public revision | `git ls-remote`, GitHub API | `HEAD` and `main` = `81802ed…`; `private: false`, visibility public. |
| 2 | README integrity | Raw GitHub fetch + SHA-256 | 200, 39,275 bytes, hash `aa90a343…5dbb36`, equal to the committed blob. |
| 3 | Foundry suite | `cd contracts && forge test` | 56 passed, 0 failed, 2 suites, exit 0. |
| 4 | Python suite | `.venv/bin/python -m pytest tests -q`, JUnit XML | `tests="117"`, `failures="0"`, `errors="0"`, `skipped="0"`, exit 0. |
| 5 | Dashboard | `npx tsc --noEmit`; `npm test` | TypeScript exit 0; 33 passed, 0 failed, exit 0. |
| 6 | Deployment gate | `bash scripts/verify-deployment.sh` | **31 checks, all passed**; 73/73 full-cycle receipts re-read; status `0x1`; block matches. |
| 7 | Independent chain state | Base Sepolia and Lasna public RPC | Vault `0x4211cCccaC705Cb185B19669D626Fd2f93122E98`; enforcer `0xcc7F393dB71703D3E1124863fC57C9445F0De211`; total value ≈126,976.68; LP share 0; last executed cycle 8; enforcer cycle 338; limits `0 4000 500 4000 20 1200 1000 600`; `limitsSet=true`; agent registered; `feeEdgeMeasured=true`; `feeAprBps=0`. |
| 8 | Bytecode | `verify-bytecode.py`, `eth_getCode` | HelmReactive 12,529 bytes, on-chain keccak `0x4573f6…3c84`; HelmVault 11,105 bytes, `0x01623f…3325`; artifact hashes `0x394817…c23b` and `0xe28d80…b2da`; all match `docs/CLAIMS.md`. |
| 9 | Decisive receipts | `eth_getTransactionReceipt`, `eth_getLogs` | Four independent receipts below, all status `0x1`, block matches. |
| 10 | Backtest reproduction | `bash scripts/reproduce-backtest.sh` | 695.3 s, exit 0, “fresh metrics match the committed metrics field for field”. Table below. |
| 11 | Chain record vs pages | `git show 81802ed:agent/ledger/chain-events.jsonl`; live `/cycles` | 322 opened, 73 full, 69 clamped, 14 economic vetoes, 5 refused, 2 rebalances, 1 autonomous exit, 248 unanswered. Page shows 73 cards and badges “73 answered” / “69 proposals clamped on chain”. |
| 12 | Live paths | Unauthenticated `curl` | `/` 200 (83 KB), `/cycles` 200 (1.10 MB), `/policy` 200 (26 KB), `/backtest` 200 (422 KB), `/proof.json` 200 (663 KB, valid JSON), `/helm-demo.mp4` 200 (1,793,879 bytes, `video/mp4`). |
| 13 | Video | SHA-256, `ffprobe`, extracted frames | Hash `88ea643b…7ccc64`, byte-identical to committed `docs/helm-demo.mp4`; 128.280 s, 1280×720, H.264. Frames show Cycle 7 clamp, Cycle 19 refusal, the `ProposalClamped`/`ProposalRejected` topic0s and the confirmed Base callback. |
| 14 | Claims digests | SHA-256 of `git show 81802ed:<path>` | Chain record `d363b0cc…a6c5`; metrics `2c17df92…0e45`; deployment record `4251cf81…8930`; video `88ea643b…7ccc64`; all match `docs/CLAIMS.md`. |
| 15 | Claims guard | `python3 scripts/check-claims.py` | “42 count phrases agree”, exit 0 — but it is blind to four stale phrasings (defect H1). |
| 16 | Live freshness | Live page vs Base Sepolia `ProposalPosted` log | Page at 08:59:06Z says “The agent's last answer was 304 minutes ago”; cycle 338 was proposed at 08:46:17Z, 13 minutes earlier (defect M1). |

### Decisive receipts

| Cycle | Chain | Transaction | Block | Result |
| ---: | --- | --- | ---: | --- |
| 7 | Lasna | `0x0ed24a17a6f20cecf751913755d6aa5b9f0cb0a37c3fb66c3c86f7aaa625cd5f` | 9,432,020 | status 1; 9,669 → 4,000 bps, clamp mask 1 (`LP_ABOVE_MAX`). |
| 7 | Base Sepolia | `0xca0880155d019e507a8839536fa67535c0541db91cfab603b71a787a3b46d0ff` | 64,605,222 | status 1; the matching rebalance. |
| 19 | Lasna | `0x742e4e01c922d498e4a8cc9a774583f4a9a5cb5b5b86c4444e273f8db9033fe2` | 9,443,589 | status 1; reason 4 (`STALE`), `ProposalRejected`. |
| 307 | Lasna | `0x2c5ce4114a8b8978b19ac441ee58b6dfdeda9f982d7e379eee6949ad6d8504d31` | 9,731,036 | status 1; 9,304 → 0 bps, mask 33 (`LP_ABOVE_MAX`, `ECONOMIC_VETO`). |

### Backtest, reproduced

| Strategy | Total return | Max drawdown | Trades |
| --- | ---: | ---: | ---: |
| Helm (model + contract rules) | −4.96% | −6.63% | 226 |
| Helm (model alone) | −4.10% | −7.15% | 111 |
| Best rate now | −25.66% | −25.70% | 438 |
| Static 50/50 | −6.68% | −8.42% | 0 |
| All lending | +0.19% | 0.00% | 0 |
| All LP | −13.56% | −16.91% | 0 |

The run finished in 695.3 s with exit 0. The script’s final lines were “reproduced: the fresh metrics match the committed metrics field for field” and `EXIT:0`. The relative +21.56% “difference” on the site is a gap to a losing best-rate baseline; it is not a positive return.

## Criterion notes

### Execution — 5/5

The system is real and runs. The two test suites and the dashboard compile and pass; the deployment gate does not trust the docs, it re-reads the chain: 31 checks, 73/73 full-cycle receipts, status and block matches. The deployed bytecode is the committed artifact in size and hash. The full backtest re-runs from the pinned snapshot and matches field for field. The four receipts above cover the clamp, the money movement, the refusal and the economic veto.

I found no failing execution path. The factual errors in the prose and the live freshness label are charged under Craft, not double-counted here.

### Integration — 5/5

This is the strongest part of the entry. `HelmReactive` on Lasna is not a logging adapter: it opens cycles, reads the proposal event from Base Sepolia, checks the envelope, refuses stale/foreign/replayed proposals, clamps to the owner’s limits, applies an economic veto, and requests the action from the vault. The vault only moves for the pinned enforcer or the callback proxy; the agent holds no funds. The 322-cycle record exercises every branch, including 14 economic vetoes and one autonomous exit with no proposal. Four decisive transactions were fetched independently and agree with the dashboard.

The integration survives the “is it real?” test: 73 judged cycles, 69 clamps, 5 refusals and a live callback path, not a diagram.

### Usefulness — 3/5

The problem is real: giving an autonomous agent a stablecoin balance is dangerous unless the allowed actions are enforced somewhere the agent cannot edit. Helm’s answer — the model proposes, the contract disposes, and the contract can act alone on a volatility breach — is a useful safety primitive, and the repository is unusually honest about the limits.

But the demonstration is not yet a product. It runs on Base Sepolia and Lasna testnets with a scripted market: 24 market-maker swaps and an 18,000 bps price shock, both labelled. The vault is 0% LP / 100% lending, the measured fee APR is 0 bps, and the 126,977 “vault value” includes the scripted shock, not yield. The strategy loses 4.96% over the out-of-sample window; all-lending returns +0.19%. There are no organic users, no mainnet deployment and no evidence that the guardrail improves a real portfolio. It proves the pattern; it does not yet prove the product.

### Craft — 3/5

The surface is strong: a clear dashboard, a 128-second video built from real logs, a generated claims registry with artifact digests, a 31-check live gate, and an explicit separation of ledger, chain record and live state. The documentation is far above the usual hackathon README.

The defects below are exactly on the surface the entry asks to be judged on — verifiable claims. The judge-facing test counts are wrong in four places, and the guard that is supposed to catch drift prints “42 count phrases agree” and exits 0. The live landing page tells a reader the agent’s last answer was 304 minutes old while the agent had answered 13 minutes earlier. Those are not cosmetic in a project whose thesis is “verify, don’t trust.”

## Defects

**Counts: 1 High, 1 Medium, 3 Low.** Two further items are owner-supplied blanks, not repository defects.

### High — stale test counts in the judge-facing documents; the claims guard misses them

The canonical registry is correct: `docs/CLAIMS.md:19-21` says **56 Foundry / 117 Python / 33 dashboard**, and the suites I ran agree. But the prose a judge reads says:

| File:line | Text | Actual |
| --- | --- | --- |
| `README.md:523` | `# 118 tests — the model and the decoding` | 117 Python tests |
| `JUDGES.md:39` | `# 118 tests` | 117 |
| `JUDGES.md:40` | `# 25 tests` | 33 |
| `docs/SUBMISSION.md:97` | “56 passing Foundry tests, 118 passing Python tests and 25 passing dashboard tests” | 56 / 117 / 33 |
| `docs/EVENT-RULES.md:208` | “pytest passes 118 (2026-12-01)” | 117 at the judged revision |

`python3 scripts/check-claims.py` prints **“42 count phrases agree with docs/CLAIMS.md”** and exits 0. Its patterns only match the contiguous forms `N Python tests` and `N dashboard tests`:

```python
(r"(\d+) Python tests", {"1": "python"}),
(r"(\d+) dashboard tests", {"1": "dashboard"}),
```

So `118 tests`, `118 passing Python tests` and `pytest passes 118` are invisible to it. The `118` in `EVENT-RULES.md` is dated 2026-12-01 and may have been true then; it is still stale for the judged revision and sits in the event scorecard. This is the one defect I would not submit with: a judge can run the two commands in under a minute and see the mismatch, and the green guard makes it worse.

### Medium — the live homepage attributes the committed snapshot’s age to the agent

At 08:59:06Z the landing page’s “live chain state / Right now” panel says:

> **stale** — The agent's last answer was 304 minutes ago.

The agent posted cycle 338 at 08:46:17Z — 13 minutes earlier — in transaction `0x5eaaad3576ea4879e12fd8e79b6252d14450750e1f1fbcbe92ece2f2271e23c8`, block 66,396,541. The 304 minutes is the age of the last `posted.at` in the committed ledger (cycle 322, around 03:55Z), computed by `ledgerFreshness` in `dashboard/src/lib/deployment.ts:525`, not by reading the live chain.

The page partly discloses the lag: the row says “Last proposal judged (committed chain record) #322”, and the same note says “The chain has opened 16 more cycles since the committed record was written.” That is why this is Medium, not High. But the sentence itself is false: it names the agent’s last answer when it means the snapshot’s. In a panel headed “Right now”, a reader will conclude the agent is down while it is answering.

### Low — Cycle 207’s card shows `verdict —` next to `ProposalClamped`

The `/cycles` card for Cycle 207 shows:

- clamp mask **17**;
- reasons `LP_ABOVE_MAX, VOLATILITY_EXIT`;
- enforced **0.00%**;
- event `ProposalClamped`, topic0 `0xf98f1b25…`;
- the `verdict` cell: **—**.

The chain record has `evaluated.txHash`, and the summary table row below the card links it as `0x10a43f…a52b57`. The card reads `cycle.chain.evaluated?.txHash` (`dashboard/src/app/cycles/page.tsx:179`) rather than the merged chain record, and the agent ledger’s `chain` object has no evaluation for this cycle. The outcome and the clamp numbers are correct; the missing link is a data-path bug, not a false verdict.

### Low — `STATUS.md` still says 38 count phrases

`STATUS.md:43`, `:45` and `:133` say “38 count phrases” guarded/agreeing; `check-claims.py` now reports **42**. This is itself a stale count in the status handoff, and it is not covered by the guard.

### Low — the video’s “636 s” names the wrong interval

The rejected card says Cycle 19 was refused “636 s after the cycle opened”. The chain record gives `openedAt` 1,795,854,807 and `proposedAt` 1,795,855,445 — 638 s open→post; 636 s is request→post (`requestedAt` 1,795,854,809). The dashboard card separately shows `627893ms`. The error is small and does not affect the verdict, but the caption names an interval it did not measure.

### Not counted as a defect

- **`/proof.json` `cycles.clampedCount` 68 vs `onChain.clampedCount` 69.** The `cycles` block is explicitly scoped to “agent ledger … filtered to the cycles in the committed chain snapshot”; the `onChain` block is the 322-cycle chain record. The labels are present, so this is not a contradiction, though a one-line note beside the number would help.
- **Cycle 19’s `open→verdict —`.** Correct for a refusal: nothing was evaluated, so there is no enforced figure, range or clamp mask. The verdict transaction is present and links to `ProposalRejected`.
- **The 126,977 vault value.** The page labels it “includes a scripted price shock — not yield” and says no performance number is computed from it. I do not treat it as a return.
- **The 118 in `EVENT-RULES.md` dated 2026-12-01.** It may have been true on that date; it is still part of H1 because it is judge-facing and no longer matches the judged revision.

## Owner-supplied blanks — not repository defects

| Field | Where | State | Consequence |
| --- | --- | --- | --- |
| Repository revision submitted | `docs/SUBMISSION.md`, “Still to fill” | blank by design; filled at submission time | The event’s A5 “no required form field empty” is blocked until the owner fills it. |
| Builder profile URL | `docs/SUBMISSION.md`, “Still to fill” | `TO BE FILLED AT SUBMISSION` | Same A5 block; only the owner can supply it. |

These are correctly separated from the code defects. The revision field should name the commit actually submitted; if the test-count fix lands first, that will be a later commit than `81802ed`.

## Unverifiable or not credited

- **BaseScan HTML pages.** BaseScan’s Cloudflare protection refuses this machine’s headless requests. The transaction facts (status, block, logs) were read through the public Base Sepolia RPC instead. I did not credit the explorer UI itself.
- **Fresh-clone install.** I did not repeat a clean `git clone` + dependency install. The suites were run in the working checkout, whose source is identical to `81802ed`; the only working-tree differences are the declared runtime files (`agent/data/base_eth_usdc_15m.jsonl`, its `.meta.json`, `agent/ledger/cycles-v2.jsonl`) and an untracked `capsule-vs-winners.md`. Runtime data was read with `git show 81802ed:<path>`.
- **DoraHacks submission and eligibility.** The entry is not submitted here; I cannot verify acceptance, the builder profile or event eligibility.
- **Organic/mainnet performance.** None exists. The testnet vault’s value includes the scripted 18,000 bps shock; I do not credit it as yield or as evidence of product-market fit.
- **Anthropic explanation path.** The paid explanation service and its deterministic fallback were not exercised by this audit; I do not credit the “plain-English explanation” claim beyond the template text visible in the dashboard.
- **v1 history (807 cycles, 171 full, 170 clamps).** It is labelled historical and outside the judged v2 record; I did not re-verify it.
- **Security audit.** The wiring, access control and bytecode are verified by the gate and by reading the contracts, but this is not a formal security audit. I credit the enforced path, not an “audited” claim.
- **The +21.56% “difference” headline.** I credit the relative comparison on the pinned backtest, not as a positive return. The model alone returns −4.10%; the gap is to a best-rate baseline that returns −25.66%.

## Verdict

This is a credible, working entry with an unusually rigorous evidence chain. The Reactive integration is real and has been exercised across 322 cycles, including the branches most demos never reach: clamps, stale refusals, replay refusals, economic vetoes and an autonomous exit. The deployment gate and the backtest reproduction are the kind of evidence a judge can actually check.

It is not yet a product: testnet only, scripted market, 0% LP, fee APR 0, and a strategy that loses money out of sample. The entry is honest about all of that, which is to its credit.

The gap between the system and its presentation is the remaining problem. The test counts are wrong in the judge’s path, the guard reports success anyway, and the live freshness label misstates the agent by hours. None of these is hard to fix; the first one is the one to fix before submitting.

**Single most important fix:** update `README.md:523`, `JUDGES.md:39-40`, `docs/SUBMISSION.md:97` and `docs/EVENT-RULES.md:208` to **56 Foundry / 117 Python / 33 dashboard**, and widen `scripts/check-claims.py` so `118 tests`, `118 passing Python tests` and `pytest passes 118` fail. Re-run the guard (expect 0 drift), the three suites and the deployment gate. That removes the only High defect and makes the first thing a judge checks agree with the first thing a judge runs.
