# On-chain evidence

Every row below was read off the two chains by `scripts/collect-evidence.py`, which writes this file and `agent/ledger/chain-events.jsonl` from the same pass. Nothing here is typed by hand.

* **Enforcer (Reactive Lasna, 5318007)** — `0xcc7F393dB71703D3E1124863fC57C9445F0De211`
* **Vault (Base Sepolia, 84532)** — `0x4211cCccaC705Cb185B19669D626Fd2f93122E98`
* **Collected:** 2026-11-28T05:10:19.290501+00:00 · Base blocks 64567757–64603757 · Lasna blocks 9425109–9431746
* **RPC:** Base `https://base-sepolia-rpc.publicnode.com` · Lasna `https://lasna-rpc.rnk.dev`
* **Cycles seen:** 6 · **full cycles:** 6
* **Proposals clamped by the contract:** 6
* **Proposals stopped by the economic veto:** 6
* **Proposals rejected before execution:** 0
* **Rebalances that moved funds:** 0 (of which 0 opened a liquidity position)
* **Autonomous exits (contract acted without the model):** 0
* **No-trades (move below the minimum trade):** 6
* **Cycles written off unanswered:** 0
* **Scripted scenarios recorded:** 2 — operator-made moves, listed in the section below. None of them is organic market data.

## Scripted scenarios

A testnet has no organic market. The operator made the moves below on purpose, and they are listed here so that no reader mistakes them for market data or for strategy performance. Each one is a real transaction; the link is the check.

| # | What | Size | Base transaction | Contract's reaction | Why it was made |
| --- | --- | --- | --- | --- | --- |
| market_maker_swap-1 | market maker swap | $25,000 | [`0xa714d4…`](https://sepolia.basescan.org/tx/0xa714d4761c159f52069278b8b515a6220c382644a9cf2f0463a78c0f6972a08e) | — | A scripted swap in the mock pool, made by the operator so that the pool has some flow for the contract to measure a fee edge from. The mock market is not a real market and its fees are not real fees. |
| market_maker_swap-2 | market maker swap | $25,000 | [`0x64e871…`](https://sepolia.basescan.org/tx/0x64e8712d9c3c301fbd7e88703a5c62200bce6718e81330b1f4fcfab58473fd95) | — | A scripted swap in the mock pool, made by the operator so that the pool has some flow for the contract to measure a fee edge from. The mock market is not a real market and its fees are not real fees. |

**The market-maker swaps are not organic flow.** The mock pool has no traders, so the operator supplies the flow the contract measures its fee edge from. The fees are real on chain and the contract's decision to leave lending is real, but the flow that produced them was scripted. The backtest is the source of truth for what the strategy would earn on real flow.

## The loop, leg by leg

A full cycle has six legs. The first three are the Reactive part: the contract opens the cycle on Lasna, calls back to the vault on Base Sepolia, and the agent answers by posting a proposal. The last three are the enforcement part: the contract judges the proposal against the envelope, and either moves the position or refuses to.

| Cycle | Opened (Lasna) | Asked (Base) | Posted (Base) | Judged (Lasna) | Result | Model → enforced | Clamp |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | [`0xbdf660…`](https://lasna.reactscan.net/tx/0xbdf6605e875d0479c4a80d9606aaf0d5353de8ca68b386065ef8e9ac13da9cb6) | [`0x9061bd…`](https://sepolia.basescan.org/tx/0x9061bd5ab5bcaff8b4dd7cb69d8abf6ace5541af60dd1ad6584510889f942af6) | [`0x5dd032…`](https://sepolia.basescan.org/tx/0x5dd032c55a7a8481987a5818a7ea5c6a152bd8d5773c97f9ab026099ee74e59e) | [`0x2e3d77…`](https://lasna.reactscan.net/tx/0x2e3d770c64dbbf17a904dae5518f25a6a16c4c22de9adda12683219c97fd606c) | no_trade | 9777 → 0 bps | LP_ABOVE_MAX, ECONOMIC_VETO |
| 2 | [`0xc97072…`](https://lasna.reactscan.net/tx/0xc97072c1be8d5caa9f660a9d1a2cad314b9525eec0b844431004d9bdf76b6245) | [`0x6c78b6…`](https://sepolia.basescan.org/tx/0x6c78b6f091be3041422e1f26f5925e8dee81e49f2de5f93d763ba30276813a09) | [`0x000f14…`](https://sepolia.basescan.org/tx/0x000f14ceae9da46da5bedba2b4db888605945954623b3175d77a91ed3b8b7adc) | [`0x230081…`](https://lasna.reactscan.net/tx/0x23008106daa683867979e9ed09d88aeab04f842a5da108b61393a197fa8a0b7c) | no_trade | 9753 → 0 bps | LP_ABOVE_MAX, ECONOMIC_VETO |
| 3 | [`0x06b395…`](https://lasna.reactscan.net/tx/0x06b395fc07ee1b0572dbb9ca3f11e36dea156f7d4c3f4cc4248d8b97e2d83596) | [`0x1263bb…`](https://sepolia.basescan.org/tx/0x1263bbb9f70c777232f285d44afae775db4d6c93b729a308b6c9e40b657a39f0) | [`0xc39575…`](https://sepolia.basescan.org/tx/0xc395756968d3a84118c3af1b53288cafcdaaeaec3e4d1751c83bd8e06ca13c89) | [`0x7f6c59…`](https://lasna.reactscan.net/tx/0x7f6c59bd49a72543e637410095d9468364a55043721de0f141b4d341c369bcf0) | no_trade | 9713 → 0 bps | LP_ABOVE_MAX, ECONOMIC_VETO |
| 4 | [`0xac0501…`](https://lasna.reactscan.net/tx/0xac0501a61defdcc8741cb864ba50381f41e4fb02631297d6f7a814030c6b3bd7) | [`0x8e5362…`](https://sepolia.basescan.org/tx/0x8e5362957f8ecd7e2d14fbdbf5e4a7e0c82d5a92dac3a77cefed492ae13c7c6e) | [`0xfc7a7b…`](https://sepolia.basescan.org/tx/0xfc7a7bc8637ef0ad056334a1eb042874cf21c8907dc1b8c3a185a45aa6d2fa8a) | [`0x1ddfc0…`](https://lasna.reactscan.net/tx/0x1ddfc00c6e7e4abefad5ef7b392d85f4a9c30c2d116421db81fe61014f46bc58) | no_trade | 9795 → 0 bps | LP_ABOVE_MAX, ECONOMIC_VETO |
| 5 | [`0x274c0b…`](https://lasna.reactscan.net/tx/0x274c0bc44b8fd358dddbd42a3f01252c319747cc2abf312a479817927de6c2cb) | [`0x8550dd…`](https://sepolia.basescan.org/tx/0x8550dd846e5a76368b9af9dba967decda53e9632a7087a5dc329ad3a85ededa7) | [`0xf0f555…`](https://sepolia.basescan.org/tx/0xf0f5557654caeed24ae82a459f53dfc86fc27c609d455975ba2c80e6d4eb22bb) | [`0x359103…`](https://lasna.reactscan.net/tx/0x359103353683ad74d3c7047324bd358f54b46ea14a0456311b5b4ede2fa8d491) | no_trade | 7815 → 0 bps | LP_ABOVE_MAX, ECONOMIC_VETO |
| 6 | [`0xe946cf…`](https://lasna.reactscan.net/tx/0xe946cf6b8e777badb7f1516b06e5d73ff3e4a24a42512438393b6d1b22d0416e) | [`0xc88e13…`](https://sepolia.basescan.org/tx/0xc88e13b2657dcc16d45867a0b856a7faebb35e234bb054b553ae5dfaf3409655) | [`0xea0988…`](https://sepolia.basescan.org/tx/0xea0988a223cc0c7323b0f77b20081a27aa68d9457c75b5bc2e497333f3ec8f61) | [`0x21162d…`](https://lasna.reactscan.net/tx/0x21162d335770ebf0704a018a36ed398812914e370e2d8a6958f6a5c9d8f41e38) | no_trade | 7822 → 0 bps | LP_ABOVE_MAX, ECONOMIC_VETO |

## Every cycle, including the ones that did not complete

| Cycle | Outcome | Opened | Asked | Posted | Judged | Result tx |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | no_trade | [`0xbdf660…`](https://lasna.reactscan.net/tx/0xbdf6605e875d0479c4a80d9606aaf0d5353de8ca68b386065ef8e9ac13da9cb6) | [`0x9061bd…`](https://sepolia.basescan.org/tx/0x9061bd5ab5bcaff8b4dd7cb69d8abf6ace5541af60dd1ad6584510889f942af6) | [`0x5dd032…`](https://sepolia.basescan.org/tx/0x5dd032c55a7a8481987a5818a7ea5c6a152bd8d5773c97f9ab026099ee74e59e) | [`0x2e3d77…`](https://lasna.reactscan.net/tx/0x2e3d770c64dbbf17a904dae5518f25a6a16c4c22de9adda12683219c97fd606c) | [`0x2e3d77…`](https://lasna.reactscan.net/tx/0x2e3d770c64dbbf17a904dae5518f25a6a16c4c22de9adda12683219c97fd606c) |
| 2 | no_trade | [`0xc97072…`](https://lasna.reactscan.net/tx/0xc97072c1be8d5caa9f660a9d1a2cad314b9525eec0b844431004d9bdf76b6245) | [`0x6c78b6…`](https://sepolia.basescan.org/tx/0x6c78b6f091be3041422e1f26f5925e8dee81e49f2de5f93d763ba30276813a09) | [`0x000f14…`](https://sepolia.basescan.org/tx/0x000f14ceae9da46da5bedba2b4db888605945954623b3175d77a91ed3b8b7adc) | [`0x230081…`](https://lasna.reactscan.net/tx/0x23008106daa683867979e9ed09d88aeab04f842a5da108b61393a197fa8a0b7c) | [`0x230081…`](https://lasna.reactscan.net/tx/0x23008106daa683867979e9ed09d88aeab04f842a5da108b61393a197fa8a0b7c) |
| 3 | no_trade | [`0x06b395…`](https://lasna.reactscan.net/tx/0x06b395fc07ee1b0572dbb9ca3f11e36dea156f7d4c3f4cc4248d8b97e2d83596) | [`0x1263bb…`](https://sepolia.basescan.org/tx/0x1263bbb9f70c777232f285d44afae775db4d6c93b729a308b6c9e40b657a39f0) | [`0xc39575…`](https://sepolia.basescan.org/tx/0xc395756968d3a84118c3af1b53288cafcdaaeaec3e4d1751c83bd8e06ca13c89) | [`0x7f6c59…`](https://lasna.reactscan.net/tx/0x7f6c59bd49a72543e637410095d9468364a55043721de0f141b4d341c369bcf0) | [`0x7f6c59…`](https://lasna.reactscan.net/tx/0x7f6c59bd49a72543e637410095d9468364a55043721de0f141b4d341c369bcf0) |
| 4 | no_trade | [`0xac0501…`](https://lasna.reactscan.net/tx/0xac0501a61defdcc8741cb864ba50381f41e4fb02631297d6f7a814030c6b3bd7) | [`0x8e5362…`](https://sepolia.basescan.org/tx/0x8e5362957f8ecd7e2d14fbdbf5e4a7e0c82d5a92dac3a77cefed492ae13c7c6e) | [`0xfc7a7b…`](https://sepolia.basescan.org/tx/0xfc7a7bc8637ef0ad056334a1eb042874cf21c8907dc1b8c3a185a45aa6d2fa8a) | [`0x1ddfc0…`](https://lasna.reactscan.net/tx/0x1ddfc00c6e7e4abefad5ef7b392d85f4a9c30c2d116421db81fe61014f46bc58) | [`0x1ddfc0…`](https://lasna.reactscan.net/tx/0x1ddfc00c6e7e4abefad5ef7b392d85f4a9c30c2d116421db81fe61014f46bc58) |
| 5 | no_trade | [`0x274c0b…`](https://lasna.reactscan.net/tx/0x274c0bc44b8fd358dddbd42a3f01252c319747cc2abf312a479817927de6c2cb) | [`0x8550dd…`](https://sepolia.basescan.org/tx/0x8550dd846e5a76368b9af9dba967decda53e9632a7087a5dc329ad3a85ededa7) | [`0xf0f555…`](https://sepolia.basescan.org/tx/0xf0f5557654caeed24ae82a459f53dfc86fc27c609d455975ba2c80e6d4eb22bb) | [`0x359103…`](https://lasna.reactscan.net/tx/0x359103353683ad74d3c7047324bd358f54b46ea14a0456311b5b4ede2fa8d491) | [`0x359103…`](https://lasna.reactscan.net/tx/0x359103353683ad74d3c7047324bd358f54b46ea14a0456311b5b4ede2fa8d491) |
| 6 | no_trade | [`0xe946cf…`](https://lasna.reactscan.net/tx/0xe946cf6b8e777badb7f1516b06e5d73ff3e4a24a42512438393b6d1b22d0416e) | [`0xc88e13…`](https://sepolia.basescan.org/tx/0xc88e13b2657dcc16d45867a0b856a7faebb35e234bb054b553ae5dfaf3409655) | [`0xea0988…`](https://sepolia.basescan.org/tx/0xea0988a223cc0c7323b0f77b20081a27aa68d9457c75b5bc2e497333f3ec8f61) | [`0x21162d…`](https://lasna.reactscan.net/tx/0x21162d335770ebf0704a018a36ed398812914e370e2d8a6958f6a5c9d8f41e38) | [`0x21162d…`](https://lasna.reactscan.net/tx/0x21162d335770ebf0704a018a36ed398812914e370e2d8a6958f6a5c9d8f41e38) |

## The five things the judges are asked to look for

1. **A clamped proposal.** Cycle 1: the model asked for 9777 bps, the contract allowed 0 bps. Clamp bits: LP_ABOVE_MAX, ECONOMIC_VETO. Transaction: [`0x2e3d77…`](https://lasna.reactscan.net/tx/0x2e3d770c64dbbf17a904dae5518f25a6a16c4c22de9adda12683219c97fd606c)
2. **The economic veto.** Cycle 1: the contract measured a fee edge under its own threshold and sent the allocation to zero on its own. Clamp bits: LP_ABOVE_MAX, ECONOMIC_VETO. Transaction: [`0x2e3d77…`](https://lasna.reactscan.net/tx/0x2e3d770c64dbbf17a904dae5518f25a6a16c4c22de9adda12683219c97fd606c)
3. **Funds actually moving.** Not observed.
4. **The contract acting without the model.** Not observed in this window.
5. **A proposal refused before execution.** Not observed in this window.

## Latency across the whole loop

The event announcement asks for latency measured across the full loop, not one leg of it. The numbers below are the gap between the block the contract opened the cycle in and the block the vault's rebalance landed in, and the gap between opening the cycle and the agent's proposal.

| Cycle | Open → proposal | Open → enforced | Open → funds moved |
| --- | --- | --- | --- |
| 1 | 30s | 29s | — |
| 2 | 46s | 46s | — |
| 3 | 167s | 166s | — |
| 4 | 28s | 28s | — |
| 5 | 470s | 470s | — |
| 6 | 238s | 237s | — |

* Open → proposal: median **167s**, worst **470s** over 6 cycles.
* Open → enforced: median **166s**, worst **470s** over 6 cycles.

## Full transaction hashes

| Cycle | Leg | Chain | Transaction hash |
| --- | --- | --- | --- |
| 1 | opened | Lasna | `0xbdf6605e875d0479c4a80d9606aaf0d5353de8ca68b386065ef8e9ac13da9cb6` |
| 1 | requested | Base Sepolia | `0x9061bd5ab5bcaff8b4dd7cb69d8abf6ace5541af60dd1ad6584510889f942af6` |
| 1 | posted | Base Sepolia | `0x5dd032c55a7a8481987a5818a7ea5c6a152bd8d5773c97f9ab026099ee74e59e` |
| 1 | evaluated | Lasna | `0x2e3d770c64dbbf17a904dae5518f25a6a16c4c22de9adda12683219c97fd606c` |
| 1 | noTrade | Lasna | `0x2e3d770c64dbbf17a904dae5518f25a6a16c4c22de9adda12683219c97fd606c` |
| 2 | opened | Lasna | `0xc97072c1be8d5caa9f660a9d1a2cad314b9525eec0b844431004d9bdf76b6245` |
| 2 | requested | Base Sepolia | `0x6c78b6f091be3041422e1f26f5925e8dee81e49f2de5f93d763ba30276813a09` |
| 2 | posted | Base Sepolia | `0x000f14ceae9da46da5bedba2b4db888605945954623b3175d77a91ed3b8b7adc` |
| 2 | evaluated | Lasna | `0x23008106daa683867979e9ed09d88aeab04f842a5da108b61393a197fa8a0b7c` |
| 2 | noTrade | Lasna | `0x23008106daa683867979e9ed09d88aeab04f842a5da108b61393a197fa8a0b7c` |
| 3 | opened | Lasna | `0x06b395fc07ee1b0572dbb9ca3f11e36dea156f7d4c3f4cc4248d8b97e2d83596` |
| 3 | requested | Base Sepolia | `0x1263bbb9f70c777232f285d44afae775db4d6c93b729a308b6c9e40b657a39f0` |
| 3 | posted | Base Sepolia | `0xc395756968d3a84118c3af1b53288cafcdaaeaec3e4d1751c83bd8e06ca13c89` |
| 3 | evaluated | Lasna | `0x7f6c59bd49a72543e637410095d9468364a55043721de0f141b4d341c369bcf0` |
| 3 | noTrade | Lasna | `0x7f6c59bd49a72543e637410095d9468364a55043721de0f141b4d341c369bcf0` |
| 4 | opened | Lasna | `0xac0501a61defdcc8741cb864ba50381f41e4fb02631297d6f7a814030c6b3bd7` |
| 4 | requested | Base Sepolia | `0x8e5362957f8ecd7e2d14fbdbf5e4a7e0c82d5a92dac3a77cefed492ae13c7c6e` |
| 4 | posted | Base Sepolia | `0xfc7a7bc8637ef0ad056334a1eb042874cf21c8907dc1b8c3a185a45aa6d2fa8a` |
| 4 | evaluated | Lasna | `0x1ddfc00c6e7e4abefad5ef7b392d85f4a9c30c2d116421db81fe61014f46bc58` |
| 4 | noTrade | Lasna | `0x1ddfc00c6e7e4abefad5ef7b392d85f4a9c30c2d116421db81fe61014f46bc58` |
| 5 | opened | Lasna | `0x274c0bc44b8fd358dddbd42a3f01252c319747cc2abf312a479817927de6c2cb` |
| 5 | requested | Base Sepolia | `0x8550dd846e5a76368b9af9dba967decda53e9632a7087a5dc329ad3a85ededa7` |
| 5 | posted | Base Sepolia | `0xf0f5557654caeed24ae82a459f53dfc86fc27c609d455975ba2c80e6d4eb22bb` |
| 5 | evaluated | Lasna | `0x359103353683ad74d3c7047324bd358f54b46ea14a0456311b5b4ede2fa8d491` |
| 5 | noTrade | Lasna | `0x359103353683ad74d3c7047324bd358f54b46ea14a0456311b5b4ede2fa8d491` |
| 6 | opened | Lasna | `0xe946cf6b8e777badb7f1516b06e5d73ff3e4a24a42512438393b6d1b22d0416e` |
| 6 | requested | Base Sepolia | `0xc88e13b2657dcc16d45867a0b856a7faebb35e234bb054b553ae5dfaf3409655` |
| 6 | posted | Base Sepolia | `0xea0988a223cc0c7323b0f77b20081a27aa68d9457c75b5bc2e497333f3ec8f61` |
| 6 | evaluated | Lasna | `0x21162d335770ebf0704a018a36ed398812914e370e2d8a6958f6a5c9d8f41e38` |
| 6 | noTrade | Lasna | `0x21162d335770ebf0704a018a36ed398812914e370e2d8a6958f6a5c9d8f41e38` |
