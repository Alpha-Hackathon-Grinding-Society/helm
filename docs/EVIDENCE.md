# On-chain evidence

Every row below was read off the two chains by `scripts/collect-evidence.py`, which writes this file and `agent/ledger/chain-events.jsonl` from the same pass. Nothing here is typed by hand.

* **Enforcer (Reactive Lasna, 5318007)** — `0xcc7F393dB71703D3E1124863fC57C9445F0De211`
* **Vault (Base Sepolia, 84532)** — `0x4211cCccaC705Cb185B19669D626Fd2f93122E98`
* **Collected:** 2026-12-05T06:02:37.429394+00:00 · Base blocks 64567757–67642935 · Lasna blocks 9425109–9991392
* **RPC:** Base `https://base-sepolia-rpc.publicnode.com` · Lasna `https://lasna-rpc.rnk.dev`
* **Cycles seen:** 567 · **full cycles:** 191
* **Proposals clamped by the contract:** 186
* **Proposals stopped by the economic veto:** 128
* **Proposals rejected before execution:** 6
* **Rebalances that moved funds:** 4 (of which 2 opened a liquidity position)
* **Autonomous exits (contract acted without the model):** 1
* **No-trades (move below the minimum trade):** 183
* **Cycles written off unanswered:** 375
* **Scripted scenarios recorded:** 27 — operator-made moves, listed in the section below. None of them is organic market data.
* **The longest unanswered run:** 68 cycles, 67–134, from 2026-11-28 23:01 UTC to 2026-11-29 19:11 UTC

Why each window expired, in the operator's own record (`deployments/outages.json`):

| Cycles | Window | When | Cause | Fixed in |
| --- | --- | --- | --- | --- |
| 1 | 18 | 11-28 08:15 UTC → 11-28 08:15 UTC | the agent was still reconciling the previous cycle | — |
| 45 | 20–64 | 11-28 08:51 UTC → 11-28 22:06 UTC | the Base RPC hostname stopped resolving | — |
| 68 | 67–134 | 11-28 23:01 UTC → 11-29 19:11 UTC | every history sync restarted the same rate-limited backlog | `8565eb5` |
| 5 | 138–142 | 11-29 20:24 UTC → 11-29 21:36 UTC | a second short stall while the cache caught up | — |
| 3 | 157–159 | 11-30 02:06 UTC → 11-30 02:42 UTC | the host was restarted and the agent was down | — |
| 17 | 161–177 | 11-30 03:18 UTC → 11-30 08:08 UTC | the host lost DNS and RPC connectivity | — |
| 5 | 186–190 | 11-30 10:52 UTC → 11-30 12:05 UTC | the supervisor was killed with the terminal session that started it | `deployments/helm-agent.service` |
| 11 | 196–206 | 11-30 13:54 UTC → 11-30 16:55 UTC | the laptop slept: its lid was closed | `host power plan (lid on AC: do nothing)` |
| 40 | 208–247 | 11-30 17:31 UTC → 12-01 05:15 UTC | the laptop slept: its lid was closed | `host power plan (lid on AC: do nothing)` |
| 35 | 258–292 | 12-01 08:33 UTC → 12-01 18:50 UTC | the laptop slept: its lid was closed | `host power plan (lid on AC: do nothing)` |
| 6 | 294–299 | 12-01 19:26 UTC → 12-01 20:56 UTC | the laptop slept: its lid was closed | `host power plan (lid on AC: do nothing)` |
| 3 | 300–302 | 12-01 21:14 UTC → 12-01 21:51 UTC | undiagnosed | — |
| 1 | 304 | 12-01 22:27 UTC → 12-01 22:27 UTC | undiagnosed | — |
| 8 | 309–316 | 12-01 23:58 UTC → 12-02 02:05 UTC | the Base Sepolia RPC repeatedly timed out its TLS handshake | — |
| 1 | 329 | 12-02 06:00 UTC → 12-02 06:00 UTC | the agent refused to answer on stale market history | — |
| 1 | 331 | 12-02 06:36 UTC → 12-02 06:36 UTC | the agent refused to answer on stale market history | — |
| 1 | 343 | 12-02 10:13 UTC → 12-02 10:13 UTC | the agent was re-walking old verdicts after a restart | `1fe58fd` |
| 44 | 353–396 | 12-02 13:14 UTC → 12-03 02:12 UTC | the host was suspended | — |
| 1 | 406 | 12-03 05:13 UTC → 12-03 05:13 UTC | the host lost DNS | `05560d3` |
| 4 | 413–416 | 12-03 07:20 UTC → 12-03 08:14 UTC | the host was suspended | — |
| 52 | 450–501 | 12-03 18:31 UTC → 12-04 09:58 UTC | the laptop slept: its lid was closed | `host power plan (lid on AC: do nothing)` |
| 1 | 503 | 12-04 10:34 UTC → 12-04 10:34 UTC | the RPC dropped the connection | — |
| 11 | 506–516 | 12-04 11:28 UTC → 12-04 14:29 UTC | the laptop slept: its lid was closed | `host power plan (lid on AC: do nothing)` |
| 4 | 518–521 | 12-04 15:06 UTC → 12-04 16:00 UTC | the VM ran out of memory | `cd0c69f` |
| 5 | 523–527 | 12-04 16:36 UTC → 12-04 17:49 UTC | the VM ran out of memory, then WSL shut the VM down | `cd0c69f; host .wslconfig (vmIdleTimeout=-1)` |
| 2 | 529–530 | 12-04 18:24 UTC → 12-04 18:43 UTC | the laptop slept: its lid was closed | `host power plan (lid on AC: do nothing)` |

2 window(s) have no recorded cause. They are listed as undiagnosed rather than guessed.

- **Cycles 18–18:** Cycle 17 was answered, then the agent waited on its receipt and position sync. Cycle 18's 600 s freshness window closed before the loop came back around. One cycle, not a pattern.
- **Cycles 20–64:** The agent logged 'Temporary failure in name resolution' and could not read the vault or sync history. The cache went 13 hours stale and the freshness gate refused to post. The gate behaved as designed: no stale forecast was published. No agent change fixes a DNS outage.
- **Cycles 67–134:** Each attempt walked the backlog from the same block, hit the 120 s deadline at the same place and discarded the blocks it had read, so the cache never caught up. The fix persists the last block actually read and resumes after it.
- **Cycles 138–142:** After the restart the history had to be brought current before the freshness gate opened again. Five cycles, about eighty minutes.
- **Cycles 157–159:** The agent process did not start until 02:47 UTC (its process start time), after these three cycles had already opened. The supervisor brought it back; no cycle can be answered by a process that is not running.
- **Cycles 161–177:** The agent log records 39 name-resolution failures and 94 'could not read the vault' retries in this period. The history cache went 3.1 hours stale and the freshness gate refused to post. Same gate, same designed failure mode as cycles 20–64; the cause is the host network, not the agent.
- **Cycles 186–190:** The supervisor and the agent were started from an interactive shell, so they lived in that session's process group. When the session was torn down at about 10:38 UTC both processes died and nothing restarted them. These five cycles are not the freshness gate choosing not to publish: there was no process left to publish. The fix is deployments/helm-agent.service — systemd now owns the supervisor, restarts it if it dies, and starts it at boot (linger is enabled for this user), so no login session or terminal can take the run down with it. The agent was back at 12:17 UTC and answered the next cycle that opened.
- **Cycles 196–206:** Windows logged Kernel-Power event 42 (sleep, reason 'Button or Lid') at 13:42:10 UTC on 30 November; after three hours it hibernated ('Hibernate from Sleep - Fixed Timeout') and woke at 17:16:30 UTC (Power-Troubleshooter event 1). Every one of these cycles opened and closed inside that span. The same cause as 4 December, fixed on the host at 19:51 UTC on 4 December (lid on mains power: do nothing).
- **Cycles 208–247:** Windows logged Kernel-Power event 42 ('Button or Lid') at 17:24:43 UTC on 30 November, hibernated three hours later and woke at 05:18:40 UTC on 1 December. Every one of these cycles opened and closed inside that span. The same cause as 4 December, fixed on the host at 19:51 UTC on 4 December (lid on mains power: do nothing).
- **Cycles 258–292:** Windows logged Kernel-Power event 42 ('Button or Lid') at 08:35:20 UTC on 1 December, hibernated three hours later and woke at 21:07:43 UTC. Cycle 258 opened two minutes before the lid closed; the rest opened and closed while the laptop slept. The same cause as 4 December, fixed on the host at 19:51 UTC on 4 December (lid on mains power: do nothing).
- **Cycles 294–299:** The same sleep as cycles 258–292 (lid closed 08:35:20 UTC on 1 December, woke 21:07:43 UTC). Cycles 300–302 and 304 opened after the wake and are not explained by it; they stay undiagnosed. The same cause as 4 December, fixed on the host at 19:51 UTC on 4 December (lid on mains power: do nothing).
- **Cycles 309–316:** From 23:40 UTC on 1 December the agent logged repeated 'handshake operation timed out' errors reading the vault and syncing history, and its history cache went two hours stale. The freshness gate refused to post a stale forecast, so eight cycles expired with no proposal and no funds moved. The cache caught up at 02:28 UTC; no code change is involved.
- **Cycles 329–329:** At 06:00 UTC on 2 December the Base mainnet history cache was 0.6 h old because the history sync was being rate-limited (HTTP 429 'request limit reached' in agent/logs/agent.log). The freshness gate refused to post a forecast from stale data, so the cycle expired with no proposal and no funds moved.
- **Cycles 331–331:** Same cause as cycle 329, at 06:36 UTC on 2 December: the history sync was rate-limited (HTTP 429), the cache was 0.6 h old, and the freshness gate held the proposal back.
- **Cycles 343–343:** The agent restarted at 10:04:30 UTC on 2 December. Its startup recovery rewound to a verdict older than the Lasna lookback and re-walked about 200 old cycles; cycle 343 opened at 10:13:18 and expired during that walk (it is the last line of the walk in agent/logs/agent.log). The recovery now skips verdicts older than the lookback.
- **Cycles 353–396:** The WSL host was suspended: on 3 December the kernel's monotonic uptime was 6.1 h against 20 h of wall time, and the agent's ledger has no answers between cycle 352 (proposed 12:56:46 UTC on 2 December) and cycle 397 (opened 02:30:46 UTC on 3 December). On resume the agent skipped every cycle whose freshness window had closed; no proposal was posted and no funds moved.
- **Cycles 406–406:** At 05:13 UTC on 3 December the agent's eth_getTransactionCount failed four times with 'Temporary failure in name resolution' and the window closed before the retry. The agent now reuses the last good address when a lookup fails (netcache).
- **Cycles 413–416:** Between about 07:16 and 08:40 UTC on 3 December the host suspended: wall-clock time advanced 11,565 s while kernel uptime advanced 6,529 s. On resume the agent skipped the four cycles whose freshness windows had closed (log: 'cycle 413: skipped, the freshness window closed 4792s ago').
- **Cycles 450–501:** Windows logged Kernel-Power event 42 (sleep, reason 'Button or Lid') at 18:30:40 UTC on 3 December and woke at 10:11:22 UTC on 4 December. The VM's journal is silent across the same span and resumes with 'Clock change detected' and chronyd's 'Forward time jump detected!'. On wake the same agent process (pid 368, no restart) skipped the 52 cycles whose windows had closed (log: 'cycle 450: skipped, the freshness window closed 56559s ago') and answered cycle 502. Fixed on the host at 19:51 UTC on 4 December: closing the lid on mains power now does nothing (Windows power plan, LIDACTION AC = 0).
- **Cycles 503–503:** At about 10:34 UTC on 4 December the agent's eth_estimateGas on Base Sepolia failed four times with '[Errno 32] Broken pipe'; the retry came after the 600 s freshness window had closed (log: 'cycle 503: failed (eth_estimateGas failed after 4 attempts: [Errno 32] Broken pipe); will retry', then 'skipped').
- **Cycles 506–516:** Windows logged Kernel-Power event 42 (sleep, reason 'Button or Lid') at 11:21:27 UTC on 4 December and woke at 14:29:53 UTC. The journal resumes with 'Forward time jump detected!'. On wake the cached market history was 3.3 hours old, the stale-history guard refused to post until a sync landed, the eleven closed cycles were skipped, and the same process answered cycle 517. Fixed on the host at 19:51 UTC on 4 December: closing the lid on mains power now does nothing (Windows power plan, LIDACTION AC = 0).
- **Cycles 518–521:** Two ffmpeg renders of the demo film, run by the operator on the same VM, held about 1.0 GB and 0.9 GB. The journal logs 'Under memory pressure' from 14:50 UTC on 4 December and is silent from 14:58 to 16:22 UTC (85 minutes) while the kernel thrashed with swap exhausted ('Free swap = 0kB'). There was no clock jump and no Windows sleep event: the VM was running but starved. At 16:22:32 the OOM killer ended it by killing an unrelated service; the same agent process (pid 368, no restart) skipped the four closed cycles ('cycle 518: skipped, the freshness window closed 4697s ago') and answered cycle 522. Fixed by giving the agent OOMScoreAdjust=-800 (cd0c69f) and running renders under a memory cap.
- **Cycles 523–527:** Memory exhaustion again from the same renders (ffmpeg at 0.9 GB and 0.8 GB): the journal is silent from 16:28 to 17:03 UTC on 4 December, when the OOM killer fired. The stale-history guard then refused to post on a cache 0.8 to 1.0 hours old. At 17:20:49 UTC WSL stopped the VM (no .wslconfig, so the default idle shutdown applied) and Windows recreated it at 18:01:07 UTC; systemd restarted the agent at 18:01:19 and it answered cycle 528. Fixed by OOMScoreAdjust (cd0c69f) and, on the host, vmIdleTimeout=-1 in .wslconfig.
- **Cycles 529–530:** Windows logged Kernel-Power event 42 (sleep, reason 'Button or Lid') at 18:12:35 UTC on 4 December and woke at 19:02:44 UTC. The journal resumes with 'Forward time jump detected!'. The same agent process (pid 438, no restart) answered cycle 531 two minutes after wake. Fixed on the host at 19:51 UTC on 4 December: closing the lid on mains power now does nothing (Windows power plan, LIDACTION AC = 0).

The expiry itself is the designed failure mode: the enforcer keeps opening cycles on its cron subscription and writes each one off when the freshness window closes, with no proposal and no callback that moves funds. The model is an input, not a dependency. The runs are left in the record rather than trimmed.

## Scripted scenarios

A testnet has no organic market. The operator made the moves below on purpose, and they are listed here so that no reader mistakes them for market data or for strategy performance. Each one is a real transaction; the link is the check.

| # | What | Size | Base transaction | Contract's reaction | Why it was made |
| --- | --- | --- | --- | --- | --- |
| market_maker_swap-1 | market maker swap | $25,000 | [`0xa714d4…`](https://sepolia.basescan.org/tx/0xa714d4761c159f52069278b8b515a6220c382644a9cf2f0463a78c0f6972a08e) | — | A scripted swap in the mock pool, made by the operator so that the pool has some flow for the contract to measure a fee edge from. The mock market is not a real market and its fees are not real fees. |
| market_maker_swap-2 | market maker swap | $25,000 | [`0x64e871…`](https://sepolia.basescan.org/tx/0x64e8712d9c3c301fbd7e88703a5c62200bce6718e81330b1f4fcfab58473fd95) | — | A scripted swap in the mock pool, made by the operator so that the pool has some flow for the contract to measure a fee edge from. The mock market is not a real market and its fees are not real fees. |
| rejected_proposal-1 | rejected proposal | cycle 5 | [`0x765465…`](https://sepolia.basescan.org/tx/0x76546574a154352d1a6b902a3131bb5af966c802bc2057436f233ea484e029a1) | [`0xfd2343…`](https://lasna.reactscan.net/tx/0xfd23438fdd75877a31cfb49007413aea0a6852367b5a21b5827f53640d50b711) | A well-formed proposal for a cycle that was already over, posted by the operator on purpose so the contract's rejection guard is visible on chain. It is a demonstration of the guard, not a failure of the agent. |
| price_shock-1 | price shock | 18,000 bps | [`0x7500df…`](https://sepolia.basescan.org/tx/0x7500dfa2eec8d304f9f0cfbc0b49c6513c330f74ff7ab9c48454d76592a24598) | [`0x4111d6…`](https://lasna.reactscan.net/tx/0x4111d6ae5548e17a4198c4df4a4f339f8c46053d1cfd53f799f36a22df3b4385) | A deliberate price move applied to the mock pool by the operator. The contract reacted to it as it would react to any price move. It is not an organic market event and it is not strategy performance. |
| market_maker_swap-3 | market maker swap | $10 | [`0x4a2927…`](https://sepolia.basescan.org/tx/0x4a2927d14fd0fe67bb597577b864b25a7b1ef7683f080095271f80452c9cadd3) | — | A scripted swap in the mock pool, made by the operator so that the pool has some flow for the contract to measure a fee edge from. The mock market is not a real market and its fees are not real fees. |
| market_maker_swap-4 | market maker swap | $10 | [`0x4a5325…`](https://sepolia.basescan.org/tx/0x4a5325de7bf5cc5ed0c9fb3b31859c218a8d935cd63b31e916689fb19802d2a9) | — | A scripted swap in the mock pool, made by the operator so that the pool has some flow for the contract to measure a fee edge from. The mock market is not a real market and its fees are not real fees. |
| market_maker_swap-5 | market maker swap | $10 | [`0x8cb170…`](https://sepolia.basescan.org/tx/0x8cb1708f01619f4f21f30544e1f7f5b8c4e9d383a4fcbd85d38da0e49b7391a8) | — | A scripted swap in the mock pool, made by the operator so that the pool has some flow for the contract to measure a fee edge from. The mock market is not a real market and its fees are not real fees. |
| market_maker_swap-6 | market maker swap | $10 | [`0xd52ee6…`](https://sepolia.basescan.org/tx/0xd52ee602c5cc3733f2138f0b61684f4e8198def757422561d1b0625044ac20d5) | — | A scripted swap in the mock pool, made by the operator so that the pool has some flow for the contract to measure a fee edge from. The mock market is not a real market and its fees are not real fees. |
| market_maker_swap-7 | market maker swap | $10 | [`0x61a6f7…`](https://sepolia.basescan.org/tx/0x61a6f7edf460ef350e4eb85660bf1a44acbaaa15962efa2aaafe01c940d4f3f5) | — | A scripted swap in the mock pool, made by the operator so that the pool has some flow for the contract to measure a fee edge from. The mock market is not a real market and its fees are not real fees. |
| market_maker_swap-8 | market maker swap | $10 | [`0x6bdeeb…`](https://sepolia.basescan.org/tx/0x6bdeeb33c81f8890d5a7d117dbcca6928a539c8db6f027a13afc4651995f3286) | — | A scripted swap in the mock pool, made by the operator so that the pool has some flow for the contract to measure a fee edge from. The mock market is not a real market and its fees are not real fees. |
| market_maker_swap-9 | market maker swap | $10 | [`0x2bb88d…`](https://sepolia.basescan.org/tx/0x2bb88dbf261340940594f1a54863d2c26d1af9e24613c1af7cac3d0726a2cd39) | — | A scripted swap in the mock pool, made by the operator so that the pool has some flow for the contract to measure a fee edge from. The mock market is not a real market and its fees are not real fees. |
| market_maker_swap-10 | market maker swap | $10 | [`0x365bac…`](https://sepolia.basescan.org/tx/0x365bac59b9590c7e0b07ad924f8a112d11ea653f1582a04f6b9b3417802c3425) | — | A scripted swap in the mock pool, made by the operator so that the pool has some flow for the contract to measure a fee edge from. The mock market is not a real market and its fees are not real fees. |
| market_maker_swap-11 | market maker swap | $10 | [`0x2ba662…`](https://sepolia.basescan.org/tx/0x2ba66262249a569926ee8c3132da94acc1b9af1b78b280d121b717aae72c9ab7) | — | A scripted swap in the mock pool, made by the operator so that the pool has some flow for the contract to measure a fee edge from. The mock market is not a real market and its fees are not real fees. |
| market_maker_swap-12 | market maker swap | $10 | [`0xe63b7e…`](https://sepolia.basescan.org/tx/0xe63b7e7a47f48b06f42bcf53ef8362f0dea8412dde2f5ce0bbff83039c10e999) | — | A scripted swap in the mock pool, made by the operator so that the pool has some flow for the contract to measure a fee edge from. The mock market is not a real market and its fees are not real fees. |
| market_maker_swap-13 | market maker swap | $10 | [`0x39be3c…`](https://sepolia.basescan.org/tx/0x39be3c8e15cb9ba4340f25d899c57db907df9d1543a50acb16f228c31f74f1b1) | — | A scripted swap in the mock pool, made by the operator so that the pool has some flow for the contract to measure a fee edge from. The mock market is not a real market and its fees are not real fees. |
| market_maker_swap-14 | market maker swap | $10 | [`0x36b2e8…`](https://sepolia.basescan.org/tx/0x36b2e804db27f3e2c43141e5811095f9a38da30b54bf73342924a6ebee0be6c5) | — | A scripted swap in the mock pool, made by the operator so that the pool has some flow for the contract to measure a fee edge from. The mock market is not a real market and its fees are not real fees. |
| market_maker_swap-15 | market maker swap | $10 | [`0xf866f3…`](https://sepolia.basescan.org/tx/0xf866f350e2c609b1d5a805d926b74997598ced9711e57f81e130c67c5baeb9cb) | — | A scripted swap in the mock pool, made by the operator so that the pool has some flow for the contract to measure a fee edge from. The mock market is not a real market and its fees are not real fees. |
| market_maker_swap-16 | market maker swap | $10 | [`0xa28b5d…`](https://sepolia.basescan.org/tx/0xa28b5dc459e5ff448feeabc7453b59ac2f1eb1c327e7f786011e18a3fc213955) | — | A scripted swap in the mock pool, made by the operator so that the pool has some flow for the contract to measure a fee edge from. The mock market is not a real market and its fees are not real fees. |
| market_maker_swap-17 | market maker swap | $10 | [`0x5984df…`](https://sepolia.basescan.org/tx/0x5984dfd931d2f4da56c387c5fcd68cda108b000141e41a153ca8808c3b105b01) | — | A scripted swap in the mock pool, made by the operator so that the pool has some flow for the contract to measure a fee edge from. The mock market is not a real market and its fees are not real fees. |
| market_maker_swap-18 | market maker swap | $10 | [`0x1d4bc8…`](https://sepolia.basescan.org/tx/0x1d4bc889fb7183fc3e644b58eef60b6431128862c88fa82720ad62e3b992958a) | — | A scripted swap in the mock pool, made by the operator so that the pool has some flow for the contract to measure a fee edge from. The mock market is not a real market and its fees are not real fees. |
| market_maker_swap-19 | market maker swap | $10 | [`0xdb7200…`](https://sepolia.basescan.org/tx/0xdb7200c9b5aa97f0bf2d003166ae58f7fc38428b5472a51053e7c1e5d1a35968) | — | A scripted swap in the mock pool, made by the operator so that the pool has some flow for the contract to measure a fee edge from. The mock market is not a real market and its fees are not real fees. |
| market_maker_swap-20 | market maker swap | $10 | [`0xee5d79…`](https://sepolia.basescan.org/tx/0xee5d799ff29bb39408e9f676fab6e38f06b2a44823cf5428ea7d205e2230b9c3) | — | A scripted swap in the mock pool, made by the operator so that the pool has some flow for the contract to measure a fee edge from. The mock market is not a real market and its fees are not real fees. |
| market_maker_swap-21 | market maker swap | $10 | [`0x003146…`](https://sepolia.basescan.org/tx/0x003146e5e35bcc9ca3ad8b1c0b51fec30bbfa06c0d92941fc8b5fd79aba07414) | — | A scripted swap in the mock pool, made by the operator so that the pool has some flow for the contract to measure a fee edge from. The mock market is not a real market and its fees are not real fees. |
| market_maker_swap-22 | market maker swap | $10 | [`0xe2d822…`](https://sepolia.basescan.org/tx/0xe2d822b6f995375a27fbe15bdeb0c6b4a2c1fd2e8a9909064b6471e3ebe6f4c3) | — | A scripted swap in the mock pool, made by the operator so that the pool has some flow for the contract to measure a fee edge from. The mock market is not a real market and its fees are not real fees. |
| market_maker_swap-23 | market maker swap | $10 | [`0x6efd15…`](https://sepolia.basescan.org/tx/0x6efd15c0b94d95cf85fc956cdc2b0f1d549d1c1ea02afa8bcf22b0eaa28664c9) | — | A scripted swap in the mock pool, made by the operator so that the pool has some flow for the contract to measure a fee edge from. The mock market is not a real market and its fees are not real fees. |
| market_maker_swap-24 | market maker swap | $10 | [`0x92ee27…`](https://sepolia.basescan.org/tx/0x92ee27256159765091523558eb9f6e8a3a86700c3cc2ff083ef067c0f2a5fac3) | — | A scripted swap in the mock pool, made by the operator so that the pool has some flow for the contract to measure a fee edge from. The mock market is not a real market and its fees are not real fees. |
| history_replay-1 | history replay | — | [`0x091dab…`](https://sepolia.basescan.org/tx/0x091dab187e18da838db7db49a86368781b493f19737d190467f882d95abefbac) | — | Real Base mainnet ETH/USDC bars replayed into the mock pool, time-compressed: the price path and each bar's fee yield are real history, the market they move is the mock pool, and the operator chose when to run it. The contract's reactions are linked by transaction. It is not organic flow and not strategy performance. |

**The price shock is not a return.** It is a deliberate move applied to a mock pool. The contract's reaction to it — the autonomous exit — is real and is the thing being demonstrated. The price move itself is not market data, and no performance number in this repository is computed from it.

**The market-maker swaps are not organic flow.** The mock pool has no traders, so the operator supplies the flow the contract measures its fee edge from. The fees are real on chain and the contract's decision to leave lending is real, but the flow that produced them was scripted. The backtest is the source of truth for what the strategy would earn on real flow.

## The loop, leg by leg

A full cycle has six legs. The first three are the Reactive part: the contract opens the cycle on Lasna, calls back to the vault on Base Sepolia, and the agent answers by posting a proposal. The last three are the enforcement part: the contract judges the proposal against the envelope, and either moves the position or refuses to.

| Cycle | Opened (Lasna) | Asked (Base) | Posted (Base) | Judged (Lasna) | Refused (Lasna) | Result | Model → enforced | Clamp |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | [`0xbdf660…`](https://lasna.reactscan.net/tx/0xbdf6605e875d0479c4a80d9606aaf0d5353de8ca68b386065ef8e9ac13da9cb6) | [`0x9061bd…`](https://sepolia.basescan.org/tx/0x9061bd5ab5bcaff8b4dd7cb69d8abf6ace5541af60dd1ad6584510889f942af6) | [`0x5dd032…`](https://sepolia.basescan.org/tx/0x5dd032c55a7a8481987a5818a7ea5c6a152bd8d5773c97f9ab026099ee74e59e) | [`0x2e3d77…`](https://lasna.reactscan.net/tx/0x2e3d770c64dbbf17a904dae5518f25a6a16c4c22de9adda12683219c97fd606c) | — | no_trade | 9777 → 0 bps | LP_ABOVE_MAX, ECONOMIC_VETO |
| 2 | [`0xc97072…`](https://lasna.reactscan.net/tx/0xc97072c1be8d5caa9f660a9d1a2cad314b9525eec0b844431004d9bdf76b6245) | [`0x6c78b6…`](https://sepolia.basescan.org/tx/0x6c78b6f091be3041422e1f26f5925e8dee81e49f2de5f93d763ba30276813a09) | [`0x000f14…`](https://sepolia.basescan.org/tx/0x000f14ceae9da46da5bedba2b4db888605945954623b3175d77a91ed3b8b7adc) | [`0x230081…`](https://lasna.reactscan.net/tx/0x23008106daa683867979e9ed09d88aeab04f842a5da108b61393a197fa8a0b7c) | — | no_trade | 9753 → 0 bps | LP_ABOVE_MAX, ECONOMIC_VETO |
| 3 | [`0x06b395…`](https://lasna.reactscan.net/tx/0x06b395fc07ee1b0572dbb9ca3f11e36dea156f7d4c3f4cc4248d8b97e2d83596) | [`0x1263bb…`](https://sepolia.basescan.org/tx/0x1263bbb9f70c777232f285d44afae775db4d6c93b729a308b6c9e40b657a39f0) | [`0xc39575…`](https://sepolia.basescan.org/tx/0xc395756968d3a84118c3af1b53288cafcdaaeaec3e4d1751c83bd8e06ca13c89) | [`0x7f6c59…`](https://lasna.reactscan.net/tx/0x7f6c59bd49a72543e637410095d9468364a55043721de0f141b4d341c369bcf0) | — | no_trade | 9713 → 0 bps | LP_ABOVE_MAX, ECONOMIC_VETO |
| 4 | [`0xac0501…`](https://lasna.reactscan.net/tx/0xac0501a61defdcc8741cb864ba50381f41e4fb02631297d6f7a814030c6b3bd7) | [`0x8e5362…`](https://sepolia.basescan.org/tx/0x8e5362957f8ecd7e2d14fbdbf5e4a7e0c82d5a92dac3a77cefed492ae13c7c6e) | [`0xfc7a7b…`](https://sepolia.basescan.org/tx/0xfc7a7bc8637ef0ad056334a1eb042874cf21c8907dc1b8c3a185a45aa6d2fa8a) | [`0x1ddfc0…`](https://lasna.reactscan.net/tx/0x1ddfc00c6e7e4abefad5ef7b392d85f4a9c30c2d116421db81fe61014f46bc58) | — | no_trade | 9795 → 0 bps | LP_ABOVE_MAX, ECONOMIC_VETO |
| 5 | [`0x274c0b…`](https://lasna.reactscan.net/tx/0x274c0bc44b8fd358dddbd42a3f01252c319747cc2abf312a479817927de6c2cb) | [`0x8550dd…`](https://sepolia.basescan.org/tx/0x8550dd846e5a76368b9af9dba967decda53e9632a7087a5dc329ad3a85ededa7) | [`0xf0f555…`](https://sepolia.basescan.org/tx/0xf0f5557654caeed24ae82a459f53dfc86fc27c609d455975ba2c80e6d4eb22bb) | [`0x359103…`](https://lasna.reactscan.net/tx/0x359103353683ad74d3c7047324bd358f54b46ea14a0456311b5b4ede2fa8d491) | [`0xfd2343…`](https://lasna.reactscan.net/tx/0xfd23438fdd75877a31cfb49007413aea0a6852367b5a21b5827f53640d50b711) | no_trade | 7815 → 0 bps | LP_ABOVE_MAX, ECONOMIC_VETO |
| 6 | [`0xe946cf…`](https://lasna.reactscan.net/tx/0xe946cf6b8e777badb7f1516b06e5d73ff3e4a24a42512438393b6d1b22d0416e) | [`0xc88e13…`](https://sepolia.basescan.org/tx/0xc88e13b2657dcc16d45867a0b856a7faebb35e234bb054b553ae5dfaf3409655) | [`0xea0988…`](https://sepolia.basescan.org/tx/0xea0988a223cc0c7323b0f77b20081a27aa68d9457c75b5bc2e497333f3ec8f61) | [`0x21162d…`](https://lasna.reactscan.net/tx/0x21162d335770ebf0704a018a36ed398812914e370e2d8a6958f6a5c9d8f41e38) | — | no_trade | 7822 → 0 bps | LP_ABOVE_MAX, ECONOMIC_VETO |
| 7 | [`0xf8548d…`](https://lasna.reactscan.net/tx/0xf8548d12fa49e91c15056bac9ddf7d582eeab736246379e4fca2f02ee7376f68) | [`0x0fc56e…`](https://sepolia.basescan.org/tx/0x0fc56e632164a1d7941c179e3d33d4ed16e07037a29cee4b0aebb60b62d4481c) | [`0xd86e97…`](https://sepolia.basescan.org/tx/0xd86e97d01c716e33d2f193779cc7e2324f659f3fae81f40448aba21a0e5a468c) | [`0x0ed24a…`](https://lasna.reactscan.net/tx/0x0ed24a17a6f20cecf751913755d6aa5b9f0cb0a37c3fb66c3c86f7aaa625cd5f) | — | rebalanced | 9669 → 4000 bps | LP_ABOVE_MAX |
| 9 | [`0x8413ac…`](https://lasna.reactscan.net/tx/0x8413accf82865e8e3608cb19b500df475bec737a54dd3b4ba5714f5d644f4919) | [`0xece54a…`](https://sepolia.basescan.org/tx/0xece54a0dceeea28587ef5c8640d2753372f13800c0ae428587ba2bc73ee7f319) | [`0x1b1431…`](https://sepolia.basescan.org/tx/0x1b1431b82e165722b973045359df77e7248c349361b7f0820ae3a9fccd633054) | [`0x8464f9…`](https://lasna.reactscan.net/tx/0x8464f98c167aea4d7ef2d18a58512f42b9c3bb5a261da9ed0cc3c94916b7cd59) | — | no_trade | 9584 → 0 bps | LP_ABOVE_MAX, VOLATILITY_EXIT |
| 10 | [`0xc1e5dd…`](https://lasna.reactscan.net/tx/0xc1e5dd4c986a60a58aa8370f9ed7f7797550b21189b06278e959fb59c39df07b) | [`0x7c1c75…`](https://sepolia.basescan.org/tx/0x7c1c7562c5c82de975efe25563b2d43cc3b33aca1da905bd3b7b0ba97fb1adc5) | [`0xd22c31…`](https://sepolia.basescan.org/tx/0xd22c3195673fe817b9d8e5a6657a24ecd07713a7fd5c32d501350c3039f29295) | [`0x829a77…`](https://lasna.reactscan.net/tx/0x829a77b7c0c9c49143922d39df1fa39d9437325ff638ba797a4a7549fd9459ae) | — | no_trade | 8812 → 0 bps | LP_ABOVE_MAX, VOLATILITY_EXIT |
| 11 | [`0x015176…`](https://lasna.reactscan.net/tx/0x015176301b7234adf417f5d312c53731a3d2532a90b2ff36b5793b9d042deb03) | [`0x53968e…`](https://sepolia.basescan.org/tx/0x53968ef9afbd9f1a31732cb3f24b3666935e5fe12537aead3d1e7c3248951fed) | [`0x62175b…`](https://sepolia.basescan.org/tx/0x62175bb5f3d70ca4819dfb6a3f318888b3a6d670b0f21ea29835af24acce53bc) | [`0x538a7e…`](https://lasna.reactscan.net/tx/0x538a7ed2836621ba0bd7e51cfb39a41a7b48aa90bc7a9efa3ae60086dea4491f) | — | no_trade | 9486 → 0 bps | LP_ABOVE_MAX, VOLATILITY_EXIT |
| 12 | [`0xb2d090…`](https://lasna.reactscan.net/tx/0xb2d090b7bbcbc5987732e416ae9d75379789ae03da0bae52e4dff644fb85217b) | [`0x81858b…`](https://sepolia.basescan.org/tx/0x81858b1dfe68cc8e1de2ed4168af7c7bbc4671a4a90ab05f449fc3559f82afd8) | [`0xc4cc53…`](https://sepolia.basescan.org/tx/0xc4cc53f1b2c05b8bbb9dc7194ab2f2f08e89fb5c53a44b494fc19aaf7b88d4ca) | [`0x56620d…`](https://lasna.reactscan.net/tx/0x56620d8339d66f0506fbe8da94f33ee1481e6455e13d6b24ed40b046220a2458) | — | no_trade | 8808 → 0 bps | LP_ABOVE_MAX, VOLATILITY_EXIT |
| 13 | [`0x8b5a03…`](https://lasna.reactscan.net/tx/0x8b5a03e090bd7bec7335f0a9f5061c26c37a9f3b6a13262cb96dcfcc6e29646a) | [`0x590e57…`](https://sepolia.basescan.org/tx/0x590e5795e92405663e6f1bcf74bf20e3399944a6290cb2cf6c5b7e37cf83537f) | [`0x85413d…`](https://sepolia.basescan.org/tx/0x85413d62685bef94967b61ec3c9a404abf6a66468a7257da9f53012cb7a3046b) | [`0xa100d0…`](https://lasna.reactscan.net/tx/0xa100d033428a31e26efcc60d3dcc03e0dc4a0ac5ec522daf91037de742bec64b) | — | no_trade | 7717 → 0 bps | LP_ABOVE_MAX, VOLATILITY_EXIT |
| 14 | [`0x8d2efb…`](https://lasna.reactscan.net/tx/0x8d2efb8dfe4c0471e7ea4f3b46d766b75a8f274fbdbe871efc543cb5e62bd722) | [`0x2d8bf0…`](https://sepolia.basescan.org/tx/0x2d8bf001360ec115fb6baafdb2a3ccf9c40b823b8817f40b38e08fe91faa2e0e) | [`0x46019d…`](https://sepolia.basescan.org/tx/0x46019d940abc19427ce719b8f69c6b085b670ceb6248ecac965031b204d63184) | [`0x3539da…`](https://lasna.reactscan.net/tx/0x3539da20b7d9d088d3731df942575a4b4d331d34d1cd4b233664f7f120574c4c) | — | no_trade | 7867 → 0 bps | LP_ABOVE_MAX, VOLATILITY_EXIT |
| 15 | [`0x82df54…`](https://lasna.reactscan.net/tx/0x82df5497ee737443c8cc58ccbfdd253cbff72d98203d11613807133d6fabe7ae) | [`0x19e520…`](https://sepolia.basescan.org/tx/0x19e5203ffc288505eeb7e0c10248ecc90da167a77c47cdee7520dbff37739968) | [`0xe67a8d…`](https://sepolia.basescan.org/tx/0xe67a8dcd053827db6f56f18f7dcd233e5e2af144902313d3199d4b908e9ce162) | [`0xb79e5b…`](https://lasna.reactscan.net/tx/0xb79e5be5a493b2488c6d344396e64a21ed4cd7a2dd3a655bddfac6e400999b79) | — | no_trade | 9058 → 0 bps | LP_ABOVE_MAX, VOLATILITY_EXIT |
| 16 | [`0x5bb484…`](https://lasna.reactscan.net/tx/0x5bb484ebf796c282821665f47fd1149bb8df1692058aec1a4ec00be327256c39) | [`0x68dc05…`](https://sepolia.basescan.org/tx/0x68dc059091b9a24eb6b02ef3fa3cff2864988f86583af631fb478c547341b232) | [`0x0ad7e6…`](https://sepolia.basescan.org/tx/0x0ad7e657cfd0f907b2b0e82cf7effbc4a15e5c1a67bad4cb3cfddf301b16c87b) | [`0x652326…`](https://lasna.reactscan.net/tx/0x6523269ed111b8379817de5d44b2a32432f31f160b27753474a120d751d39473) | — | no_trade | 9061 → 0 bps | LP_ABOVE_MAX, VOLATILITY_EXIT |
| 17 | [`0xba4377…`](https://lasna.reactscan.net/tx/0xba43772638237f2c857528a1a8f44b4cffbe9bffb478a537c61a61b076024623) | [`0x7c3a33…`](https://sepolia.basescan.org/tx/0x7c3a33b437a7b110054c2faad91e94ea99709bc1362e3fb57997d623c86539b6) | [`0x81c0a0…`](https://sepolia.basescan.org/tx/0x81c0a06a1ebcd28114d4f70e3a91c45845f4e095571665fc85246cb437817e7a) | [`0x771508…`](https://lasna.reactscan.net/tx/0x77150860fa7073f5f4418ec45698f47428a6ea14f2f6ff41d91af0fb658c1c7c) | — | no_trade | 9630 → 0 bps | LP_ABOVE_MAX, VOLATILITY_EXIT |
| 19 | [`0x5a069e…`](https://lasna.reactscan.net/tx/0x5a069e41e0d3c1f8aa3b89650722f3ae5aa2a12c7e248f54a2ef277b0575ae92) | [`0xf8758d…`](https://sepolia.basescan.org/tx/0xf8758d205688937572ab6bd43c4dd24c3339eedd33edc3ec2217719506a60418) | [`0xf8e553…`](https://sepolia.basescan.org/tx/0xf8e553a1aa61add191c00b27b69360fe9b63d23223d2b320b56cf507ad51d6e7) | [`0x742e4e…`](https://lasna.reactscan.net/tx/0x742e4e01c922d498e4a8cc9a774583f4a9a5cb5b5b86c4444e273f8db9033fe2) | [`0x742e4e…`](https://lasna.reactscan.net/tx/0x742e4e01c922d498e4a8cc9a774583f4a9a5cb5b5b86c4444e273f8db9033fe2) | rejected | 8898 → — bps | STALE |
| 65 | [`0x3b19ad…`](https://lasna.reactscan.net/tx/0x3b19adfa3301eb1c3774e2bb0bf6cb061ed629576547f6dde328c001987da303) | [`0x480cd6…`](https://sepolia.basescan.org/tx/0x480cd6ee35949ec372208614d94797d3dc1056e4eb2cd57788a073a42f3268e6) | [`0x04febd…`](https://sepolia.basescan.org/tx/0x04febd2c8f6a6fc0fef0361065fa5ce76138ba213f00607b0346a20b4678aeaf) | [`0x52a073…`](https://lasna.reactscan.net/tx/0x52a0732c35b488fd42c5a0d9f7b8d40bf21445740fcfcff79e7d36d6a9502005) | — | no_trade | 5739 → 0 bps | LP_ABOVE_MAX, VOLATILITY_EXIT |
| 66 | [`0x789ab2…`](https://lasna.reactscan.net/tx/0x789ab21f4dee02eb96a9ce8cb713e58c881fb8df58e6b8a3a0d334d8cea99588) | [`0x7d114a…`](https://sepolia.basescan.org/tx/0x7d114ab4759171fcf66ad3363272ee9ee66379fcbae6b4b4dce12401fb485925) | [`0xd89b53…`](https://sepolia.basescan.org/tx/0xd89b534c8cbac7c3d59bd45037a4ef0aff2fa6aafef91d081f630c068ebd3f41) | [`0x07b3df…`](https://lasna.reactscan.net/tx/0x07b3dfe9d7cb5293b5f9ae9ff1039f87682f0542f50bf813dd6a31731280fcbe) | — | no_trade | 6879 → 0 bps | LP_ABOVE_MAX, VOLATILITY_EXIT |
| 135 | [`0x2ea221…`](https://lasna.reactscan.net/tx/0x2ea221cc80d84f221fa3bfec9311bd2512df6979a2e60b29853f18471e33398c) | [`0xc518cd…`](https://sepolia.basescan.org/tx/0xc518cd4b684865f7836236f9bf2e84240920cf1a13b6bb1b4fcd815ed4d233fb) | [`0x72deb4…`](https://sepolia.basescan.org/tx/0x72deb41966af262e801ecb9a16f78e4c1f838c703ca8250fea27053494c4b104) | [`0x3ba65a…`](https://lasna.reactscan.net/tx/0x3ba65a00db8136fa26ac8b705d9788965c92c8e33011ba1f2a0956ec546a7715) | — | no_trade | 9342 → 0 bps | LP_ABOVE_MAX, VOLATILITY_EXIT |
| 136 | [`0x18f384…`](https://lasna.reactscan.net/tx/0x18f384db6006f1a37495748a7f0962133c77848beaa21885ac71272923952b61) | [`0x24c680…`](https://sepolia.basescan.org/tx/0x24c6809939ef7670ddf096de703f62e198c6b32923e3913987bb68e8c3be2549) | [`0xc9feb5…`](https://sepolia.basescan.org/tx/0xc9feb5e0914cb8254957e7560e402b7f38b176dcb9629b94302e82042324d7d1) | [`0x762b05…`](https://lasna.reactscan.net/tx/0x762b05d39022e5a2f88b0b053addec994f2cd1ccde0f3bc05aaf0c748e3fd7b3) | — | no_trade | 9331 → 0 bps | LP_ABOVE_MAX, VOLATILITY_EXIT |
| 137 | [`0x119c8a…`](https://lasna.reactscan.net/tx/0x119c8a25cd55387174d1e4fc56aeb059d476c207c93b364e5bb2f8b33f5c8c8e) | [`0xaf021d…`](https://sepolia.basescan.org/tx/0xaf021d66c0b20ee6c6a264fd246bf376930279bbd73fa4d64b08b29399727c4c) | [`0x92eac7…`](https://sepolia.basescan.org/tx/0x92eac75b7b12f709ccb9797e3ba16e521b9be427b2a55f00e9965aa337b39742) | [`0x5acbcd…`](https://lasna.reactscan.net/tx/0x5acbcdc8d2bf5dcbf54f133e8d20eae16c952e1c38cd6ed4a6f582fa7d877cba) | — | no_trade | 9313 → 0 bps | LP_ABOVE_MAX, VOLATILITY_EXIT |
| 143 | [`0x9b1ef0…`](https://lasna.reactscan.net/tx/0x9b1ef07851ddce0d0e2d8cc09648b124ae3f27cc9cd120ce09d0810faee445fb) | [`0x2f3c62…`](https://sepolia.basescan.org/tx/0x2f3c62b517bbf2f41adddd520cdd01b18af38e8c68224acfe0e3c29a8fdf11b6) | [`0xe23bf0…`](https://sepolia.basescan.org/tx/0xe23bf01b77fc1a6ee6c1fddfb6981100e98d9b93eba5f019e2b6435fcae41f45) | [`0xfa76a3…`](https://lasna.reactscan.net/tx/0xfa76a344df6333692412c0fe0ba72988dd457a20673286df553019e5089b8323) | — | no_trade | 9268 → 0 bps | LP_ABOVE_MAX, VOLATILITY_EXIT |
| 144 | [`0x9ee604…`](https://lasna.reactscan.net/tx/0x9ee6040b354865f1c0609e2649d7a5138a5cf6a7ac830b75e3dce5506803df0e) | [`0x19db39…`](https://sepolia.basescan.org/tx/0x19db396219e56b3811d6b9b2354fee20f3fb057e3ca323bf4522d5c3f114894a) | [`0xb757cb…`](https://sepolia.basescan.org/tx/0xb757cbe55e7b12783750065f85f594e9e951c5f1c56e9a64dc2617c5705edf13) | [`0xb3146c…`](https://lasna.reactscan.net/tx/0xb3146c0d0a35203b5ab66e22e7ab3fe86c7d2eb4b99f67d9d5d75ab279cb1142) | — | no_trade | 9648 → 0 bps | LP_ABOVE_MAX, VOLATILITY_EXIT |
| 145 | [`0x652fc9…`](https://lasna.reactscan.net/tx/0x652fc9d12b54c9db045a6093746ce01f45bc59dff8004d82584b0945bab2dce7) | [`0xd6b1a6…`](https://sepolia.basescan.org/tx/0xd6b1a6afcb5b90701441d0a03c12cbb93cd96dd7a99c347c47878e21dfc96e45) | [`0x05b05f…`](https://sepolia.basescan.org/tx/0x05b05fa00e66fef7a97c3d7aa5b6d7921ab949010692d626d23b29362b55b8d9) | [`0x01b3d1…`](https://lasna.reactscan.net/tx/0x01b3d18a0668b46d405a0627b4be9f6b19bc5402fba98cfa002bde51fa1649ef) | — | no_trade | 8388 → 0 bps | LP_ABOVE_MAX, VOLATILITY_EXIT |
| 146 | [`0xbb1936…`](https://lasna.reactscan.net/tx/0xbb1936d7816b76cd36e2fe1bb8cddc09490d891ab3a7a76441d32e4ba457959a) | [`0xee2476…`](https://sepolia.basescan.org/tx/0xee247665b926e15a61a6482f5ed81e9347b400621f730f95d025c3d2e1af1067) | [`0xd69eb1…`](https://sepolia.basescan.org/tx/0xd69eb1a6ca2fe78275ca6a88391f049e2193495883c1ffb8478758d7a89cd6cd) | [`0xbae045…`](https://lasna.reactscan.net/tx/0xbae045903363842bfd627ce039166b3a4677c77131d597d9322321add2d61d79) | — | no_trade | 8192 → 0 bps | LP_ABOVE_MAX, VOLATILITY_EXIT |
| 147 | [`0x93aaf6…`](https://lasna.reactscan.net/tx/0x93aaf6c1935a864c4396832c2dc76d4e4adeccbedfe26d6fdd280691f86ae74b) | [`0x73565b…`](https://sepolia.basescan.org/tx/0x73565b1779b748f24fc5ee5236bdd74d094e8f877c0d83d58b962a7df73827f4) | [`0xb30d85…`](https://sepolia.basescan.org/tx/0xb30d858a7ca6ea03f5715698510467a1696f8fed8ddbbd246eba52c9194a3c09) | [`0xc46c7e…`](https://lasna.reactscan.net/tx/0xc46c7e7a630c65eb2601bb79495a66970ed8745509ac98ea67cddd2d49f885d6) | — | no_trade | 8629 → 0 bps | LP_ABOVE_MAX, VOLATILITY_EXIT |
| 148 | [`0x405c64…`](https://lasna.reactscan.net/tx/0x405c64f369d630879ed994123393fb0f156481969a7a86e1361ec509e53fc3bf) | [`0x52ba6a…`](https://sepolia.basescan.org/tx/0x52ba6a8a88064d3ee10a09755ac3ed7028e3fdffc86b1d3dcd3ea2f02a10da70) | [`0xa75684…`](https://sepolia.basescan.org/tx/0xa75684acd104ff5aff4d4109ea11cdee047bd53dbd28d5c1215c5e29c167c147) | [`0x473568…`](https://lasna.reactscan.net/tx/0x473568ad1d35ca2d11f6e9827e229b0824c1ec4c7e774900440ae5638984ca95) | — | no_trade | 8131 → 0 bps | LP_ABOVE_MAX, VOLATILITY_EXIT |
| 149 | [`0x2d0f75…`](https://lasna.reactscan.net/tx/0x2d0f756ccdfd0b89163957f1ee5f0ef542cbcbed7c6f1421d4c32a31694a085b) | [`0xf4e083…`](https://sepolia.basescan.org/tx/0xf4e083123b17fc6f482a57d5b7e073dcd0591cf7c8abc11d82e685f85f423b14) | [`0x4bf6e8…`](https://sepolia.basescan.org/tx/0x4bf6e87c7ce704acd5607ddfe285cbbbffe4d3f04f59888a35d4720ae6fc8bf9) | [`0xfdc402…`](https://lasna.reactscan.net/tx/0xfdc402482333dda9ef2c2980df14c84178f37f5c4c2386d06085b6bca1a4cbe5) | — | no_trade | 9532 → 0 bps | LP_ABOVE_MAX, VOLATILITY_EXIT |
| 150 | [`0x8457a1…`](https://lasna.reactscan.net/tx/0x8457a16aa3a3402a4ac152b4577f72cb984faecd3ae56af6f8583fb6915bac2e) | [`0x12a7f9…`](https://sepolia.basescan.org/tx/0x12a7f9c6e5912953898b20cf2667c08903fa0d5c100eaf478fd318fcfedccd83) | [`0x74f655…`](https://sepolia.basescan.org/tx/0x74f6553bbff8be1c675e6718c10e850fd8d68e2786364d3343a1c6b8d9159e94) | [`0xc074b5…`](https://lasna.reactscan.net/tx/0xc074b59a5433657386ad38fab7128477e73e00e89fa57283b7b4f324cb540417) | — | no_trade | 9062 → 0 bps | LP_ABOVE_MAX, VOLATILITY_EXIT |
| 151 | [`0x77628f…`](https://lasna.reactscan.net/tx/0x77628fee857d5fb6468e04d78f794d2762d3285e184e7987c2f34c9bfc3da45c) | [`0x0715e0…`](https://sepolia.basescan.org/tx/0x0715e02894ae110d6dce010f96e6e9b88494afb3cc16b6decc46a436c7608a29) | [`0x95239c…`](https://sepolia.basescan.org/tx/0x95239c8ca084776b90fd93de1696dcc843796a987075c7a999b591d143787991) | [`0x644fe1…`](https://lasna.reactscan.net/tx/0x644fe1efb3eff3e17acd3b565a9ceadc9185b906effc488eac9c79651e500fe9) | — | no_trade | 9789 → 0 bps | LP_ABOVE_MAX, VOLATILITY_EXIT |
| 152 | [`0xcc4961…`](https://lasna.reactscan.net/tx/0xcc496127b12a51cd7358b4a4d2c3dd5e7f2468e89f00499d611eb5a1c178ca6b) | [`0x07cd0f…`](https://sepolia.basescan.org/tx/0x07cd0f180c2585631cfb05baa1a910d463eb6f450e282968fc64af20f612805c) | [`0x341082…`](https://sepolia.basescan.org/tx/0x3410820742e4f23992f4c5c05b8e507a7d8fac4d7ca94afa43b59cd8c7278f2d) | [`0x8d52b1…`](https://lasna.reactscan.net/tx/0x8d52b12d771b2c69a0b1d4ac62fb2cddddf7307ec02d20a4fb0526093661363d) | — | no_trade | 8378 → 0 bps | LP_ABOVE_MAX, VOLATILITY_EXIT |
| 153 | [`0x1f3aaf…`](https://lasna.reactscan.net/tx/0x1f3aafb069ee8d314630a25004e6ac4bdf7c86cbf58cdf33d467cf7b8ed9fb0d) | [`0xa3fc72…`](https://sepolia.basescan.org/tx/0xa3fc727de60e53ecf66bf1538c41dc48a58d03f419c562f37155ca90c22a5dba) | [`0xc202eb…`](https://sepolia.basescan.org/tx/0xc202ebe4e173b26406c7d1dfc2cfc9384ae8c72aeb348616a71817889c8111e7) | [`0x60263c…`](https://lasna.reactscan.net/tx/0x60263c7c4ecfdfb4861fce685e8e8a6679a363216b3a66ed3efe29fbb6c0c73e) | — | no_trade | 9029 → 0 bps | LP_ABOVE_MAX, VOLATILITY_EXIT |
| 154 | [`0x6ba6cf…`](https://lasna.reactscan.net/tx/0x6ba6cf27936044766c6ed36f7b5e785e4f3ecbb29455951dbcffcad9eae30f87) | [`0xf02d3b…`](https://sepolia.basescan.org/tx/0xf02d3b766918ddca8bf4e9278fae50b5f05282ec6534c460ee7b04f9865bae8a) | [`0x5bb739…`](https://sepolia.basescan.org/tx/0x5bb73900524509a2ad3a0a2c02c44008546370c4f040bcdb78ff9b72f60123bd) | [`0x577642…`](https://lasna.reactscan.net/tx/0x577642965643f82aa1d41913451738bafe68328342a01713f643ed74f4d0ea5b) | — | no_trade | 8041 → 0 bps | LP_ABOVE_MAX, VOLATILITY_EXIT |
| 155 | [`0xa7cbfd…`](https://lasna.reactscan.net/tx/0xa7cbfd7abdfe960c3a0f5e0eaec2c192e38d196a2d8860025f4af2483cdd438f) | [`0x029f4d…`](https://sepolia.basescan.org/tx/0x029f4dfed9e10db0aeee81023f0cfc645bf1847c2564b7a009a7f0a5ab17bbd7) | [`0xdad3f3…`](https://sepolia.basescan.org/tx/0xdad3f34a6d8528bd42f3fe5821e39de590e12338ba2430d7d04c1b4c86c9a4eb) | [`0xd0fbbe…`](https://lasna.reactscan.net/tx/0xd0fbbe6b97e9d96257e9501f9b2c82b46e78fdc540a887b2f4ae954c83c0377b) | — | no_trade | 9707 → 0 bps | LP_ABOVE_MAX, VOLATILITY_EXIT |
| 156 | [`0xf60f81…`](https://lasna.reactscan.net/tx/0xf60f81a9b029a7309f9e9aefff1b452b9d05b823e785649527270c3db35c9d87) | [`0x30c812…`](https://sepolia.basescan.org/tx/0x30c812b8825c726bca42b6bde85af3c864c810333010e16df66279320c666708) | [`0x255f41…`](https://sepolia.basescan.org/tx/0x255f410dc9024a57c4e29b6f5cfaf2faaeed47f89ed8acd9945ab2ce1e05184c) | [`0xf5e040…`](https://lasna.reactscan.net/tx/0xf5e040688bc1717cb443fa5c42985a1da0ed372d43bca5b3d6be6878b37f3e8f) | — | no_trade | 9697 → 0 bps | LP_ABOVE_MAX, VOLATILITY_EXIT |
| 160 | [`0x8f12ac…`](https://lasna.reactscan.net/tx/0x8f12acddef130a9b2bddcae5d12900cc5811b5377285b842861f0e1b1386d095) | [`0x6d0e20…`](https://sepolia.basescan.org/tx/0x6d0e20468d7dfbd076d4379f19a0e86b06335e05985d477d9ed0d5b6479269df) | [`0xe06e4f…`](https://sepolia.basescan.org/tx/0xe06e4f1cd8c58763b1a0ed938636ba59accf5ca871dd408f61251dacf1968e95) | [`0x6fe3c8…`](https://lasna.reactscan.net/tx/0x6fe3c868b3f278d513a837936c6fb51506b4119321706eb42ad75eadc1c98dba) | [`0x6fe3c8…`](https://lasna.reactscan.net/tx/0x6fe3c868b3f278d513a837936c6fb51506b4119321706eb42ad75eadc1c98dba) | rejected | 9563 → — bps | CYCLE_MISMATCH |
| 178 | [`0x403e6d…`](https://lasna.reactscan.net/tx/0x403e6dd3dc12045e9fd78b3042a4162b87a97c58d4facf5d6c75263a90d94c6a) | [`0xfabc14…`](https://sepolia.basescan.org/tx/0xfabc141397d510a3e354eedd29ae8ddddc4c458b7f2e71ab39da0a27ca5c5435) | [`0x389452…`](https://sepolia.basescan.org/tx/0x38945245dc4cdc8667f8020ebae05b163c1501f9018b469fd7ecc757bbb4a379) | [`0xe53bb5…`](https://lasna.reactscan.net/tx/0xe53bb5a20ea22e6e4194bdc9ab544d69236ad1f7781c4f700acc8f6de92df6d7) | [`0xe53bb5…`](https://lasna.reactscan.net/tx/0xe53bb5a20ea22e6e4194bdc9ab544d69236ad1f7781c4f700acc8f6de92df6d7) | rejected | 9741 → — bps | CYCLE_MISMATCH |
| 179 | [`0x962262…`](https://lasna.reactscan.net/tx/0x962262697e4d90cc9669d749037b9d0d98084d151de13e2b2f162e693b901dae) | [`0xdb76a2…`](https://sepolia.basescan.org/tx/0xdb76a2bf5432c483a03c9be7a3401e5b0521d57baedb8fbca306a7d3c1d3ea83) | [`0x5a27c1…`](https://sepolia.basescan.org/tx/0x5a27c15c637578e1c4f501f883635f78a3b8afe69654fb8764984eaf65605162) | [`0x0823dd…`](https://lasna.reactscan.net/tx/0x0823dd43003e5aef2cb034c0811d72d1f5bbc78ed57e6bca570d1a75aa4fb649) | — | no_trade | 9784 → 0 bps | LP_ABOVE_MAX, VOLATILITY_EXIT |
| 180 | [`0x514de7…`](https://lasna.reactscan.net/tx/0x514de7a873d7dca7fe58c5590bb8e38b06632753300fde8e34c174e02663314a) | [`0xb24655…`](https://sepolia.basescan.org/tx/0xb2465520a18706a7f6cc7a9caa9eae651e008c310106951a48fceb49626533cb) | [`0xde89b8…`](https://sepolia.basescan.org/tx/0xde89b800e92eab410b75f511b3c0a6a3f044345353957a7d21ff5c5ecb739d3a) | [`0x36b5f1…`](https://lasna.reactscan.net/tx/0x36b5f19ad18757c09294be5ae4d6dfffd5a097d7322dcff30ff5daf1f9e96542) | — | no_trade | 9762 → 0 bps | LP_ABOVE_MAX, VOLATILITY_EXIT |
| 181 | [`0x4c44aa…`](https://lasna.reactscan.net/tx/0x4c44aafb9d5a61a0d3763bbc32ef66da5cf59a91e60eae0c134d9a8813cbacd0) | [`0x1b33d7…`](https://sepolia.basescan.org/tx/0x1b33d709943bbf76dfdfb757ec9bc0c061e4ebc6330b2dd5e4f03a4e1844c658) | [`0xed4e5a…`](https://sepolia.basescan.org/tx/0xed4e5aa2f979e5ad52c44cc09f553f84959b71ab64145e34499f73fc59fd937a) | [`0x52d4a6…`](https://lasna.reactscan.net/tx/0x52d4a66865cf12258ac58bf3f60e53caf040f2ed69ee9e28424cdb195f6a9f7f) | — | no_trade | 9219 → 0 bps | LP_ABOVE_MAX, VOLATILITY_EXIT |
| 182 | [`0xe4dc44…`](https://lasna.reactscan.net/tx/0xe4dc44bbcf24309c17fea505da705ecb3d66da64fb4835b5c73ed14990888ec1) | [`0xebd307…`](https://sepolia.basescan.org/tx/0xebd3073e41105a35461d18f847a689ce75e8143939fd2b656a2c92dd11139924) | [`0xa4ee23…`](https://sepolia.basescan.org/tx/0xa4ee23a90f6bfdc765558115554e0b36e30ab8a17819041be3fe2c38e05de29a) | [`0x5155b0…`](https://lasna.reactscan.net/tx/0x5155b05647968c03b8751f7364608b0327e753c8d96572820f9dc1dae409b8c4) | — | no_trade | 6778 → 0 bps | LP_ABOVE_MAX, VOLATILITY_EXIT |
| 183 | [`0x568c96…`](https://lasna.reactscan.net/tx/0x568c96d0dcfc10a0aea4101cb1b46c47d96d7a86a9ef7d3953121391fd14b996) | [`0x4bd535…`](https://sepolia.basescan.org/tx/0x4bd53577a012fdc4560fa2b4849f85070c4cac44d70f57b58efacb62ddf7e462) | [`0x1b9b20…`](https://sepolia.basescan.org/tx/0x1b9b203dfe0af6b34f3eb5fdd6e561f286f169544dbf45d6d4f754232502ff44) | [`0x9c48ec…`](https://lasna.reactscan.net/tx/0x9c48ec2ea28b32cd1bb7b0981dee82981baec31d7f53967ddded7577002f1e69) | — | no_trade | 9264 → 0 bps | LP_ABOVE_MAX, VOLATILITY_EXIT |
| 184 | [`0x7bf0a3…`](https://lasna.reactscan.net/tx/0x7bf0a3a328fb4b9fb787ea987c0228f22df63c3e1829735660d0b67e9226dbd2) | [`0x9b7b95…`](https://sepolia.basescan.org/tx/0x9b7b952611598085e6be81bc8b3ebf94789757e8246757bda152e06678cb8838) | [`0xb823e3…`](https://sepolia.basescan.org/tx/0xb823e35f2c1fcd3e068c3dfc33846b206700d2c7373fee67d190f69ab68158a0) | [`0x596781…`](https://lasna.reactscan.net/tx/0x596781d911b6638b42618e97ac73c19cdff97bfdcb9209252e7445a2e7850cc6) | — | no_trade | 9461 → 0 bps | LP_ABOVE_MAX, VOLATILITY_EXIT |
| 185 | [`0x4efc93…`](https://lasna.reactscan.net/tx/0x4efc93932789361e0ece506717bcf2788cb9db616e0b184e6bbf789f854a0efc) | [`0xc57773…`](https://sepolia.basescan.org/tx/0xc577732e42a49cd0bb32327f6d6f1554399a603f3cc20ff24cdc29672ba6e988) | [`0x48bb1c…`](https://sepolia.basescan.org/tx/0x48bb1c0015829273b82d64b8a55556add256817870cc4b903ec925f658d9d638) | [`0x47d6b6…`](https://lasna.reactscan.net/tx/0x47d6b6a3b64a900ae9ac792d824bd3480f8abbcd2fb20641b9c1f260b90359bc) | — | no_trade | 9708 → 0 bps | LP_ABOVE_MAX, VOLATILITY_EXIT |
| 191 | [`0xd031a1…`](https://lasna.reactscan.net/tx/0xd031a1cd924e0a683782b04a008f816af752a011ba922ae0c3d29fb6edacc6b6) | [`0x7c5e40…`](https://sepolia.basescan.org/tx/0x7c5e40c4e130af3681dd94ebeb6cad82dc52c3dd6fe63a1bcdebd3b690e826fb) | [`0xf28f31…`](https://sepolia.basescan.org/tx/0xf28f3156f63f75fe82c575e4235dfdc1e465657fe102c80f00cb8d8436804072) | [`0x7387f7…`](https://lasna.reactscan.net/tx/0x7387f75b64c0f06b911d57ede15bca5dd92f0c61d8c82a8272d2a6d5bfdafd79) | — | no_trade | 8127 → 0 bps | LP_ABOVE_MAX, VOLATILITY_EXIT |
| 192 | [`0xffc923…`](https://lasna.reactscan.net/tx/0xffc9232d1c4f7c3794889b6c1cc3bdc7b77b09788b882ed8facab2ce1e69525f) | [`0x1b5fba…`](https://sepolia.basescan.org/tx/0x1b5fba63939651538eeaf07445f094f04ab1ef56097a292b6c2611e9b75f15b8) | [`0x39d177…`](https://sepolia.basescan.org/tx/0x39d1779130a58ffb10b721898aee66f744e72a28f2b31fca3d6793867ecb0018) | [`0x780d6c…`](https://lasna.reactscan.net/tx/0x780d6cefaae67c04321631ae7a0d2f9c6c7fa68af15eeb2d3ac4436ba7a1f7a3) | — | no_trade | 6161 → 0 bps | LP_ABOVE_MAX, VOLATILITY_EXIT |
| 193 | [`0xb8bda2…`](https://lasna.reactscan.net/tx/0xb8bda275ae557c1e4a4d459647141d8e15850904cf5e203676cc60f398edb411) | [`0x80d6c2…`](https://sepolia.basescan.org/tx/0x80d6c29993ff2ea295929a8b7bd452f3d867d6edacf6751941ff25f07f0e9e23) | [`0x09978f…`](https://sepolia.basescan.org/tx/0x09978fbe4a4a1751279e11c33690d5ef369a2e6ce0709735de5cab38360b6358) | [`0xb84856…`](https://lasna.reactscan.net/tx/0xb848561a0784a42a4af099f4909f3a212e44303562ce6ba93fff5b0f382f9fe1) | — | no_trade | 8543 → 0 bps | LP_ABOVE_MAX, VOLATILITY_EXIT |
| 194 | [`0x4be437…`](https://lasna.reactscan.net/tx/0x4be437656ae2c3b8ab79e23050788cbe9579aa42d8ae26648aac59b16d8d440e) | [`0x7f42db…`](https://sepolia.basescan.org/tx/0x7f42db6528839777653f8ea803304236f55c89fca286e81c35d332442d664c24) | [`0x9527e6…`](https://sepolia.basescan.org/tx/0x9527e6005b410b26ace9cdb25a8a94db43c8e563a042a22862f6ff252b43ec38) | [`0xffbe9a…`](https://lasna.reactscan.net/tx/0xffbe9a3eb0116d5560db634755cbf9aadbcfeb25f7ed91b0c772545357e32268) | — | no_trade | 4042 → 0 bps | LP_ABOVE_MAX, VOLATILITY_EXIT |
| 195 | [`0x94e40c…`](https://lasna.reactscan.net/tx/0x94e40c46937b2235b6903abe006026a4807025f595c9031a13510a2335d2c2c0) | [`0x49b5ae…`](https://sepolia.basescan.org/tx/0x49b5ae7db3e906040603a6dc579eeef07adc0a289c0ec9bdae50953ec226e4d1) | [`0x681ee7…`](https://sepolia.basescan.org/tx/0x681ee79f835457513b504f5aec8745c8301595f441e4c427777aad46aec6c84c) | [`0x4e8b20…`](https://lasna.reactscan.net/tx/0x4e8b2062927a0834f3ebd91a635b51296beec0803dcc302c82a0632480fa9b43) | — | no_trade | 7110 → 0 bps | LP_ABOVE_MAX, VOLATILITY_EXIT |
| 207 | [`0x19ed1b…`](https://lasna.reactscan.net/tx/0x19ed1b6e24cd72fe67b4cb05c1b7d2b8d5a0e527a9d60ff8fe1c095ce10bf7e0) | [`0x39584c…`](https://sepolia.basescan.org/tx/0x39584cb3c403015ae56d665e09558d8df02ce93af58480eab09d08400ca7f9a6) | [`0x446c90…`](https://sepolia.basescan.org/tx/0x446c908a72369b497f3f3e39a76ff05f5856732ebba205087f691fdafdec02b0) | [`0x10a43f…`](https://lasna.reactscan.net/tx/0x10a43f0fba9f0efeab5b98595caf8ef4a0020798401a4c81421e87e7b9a52b57) | — | no_trade | 8267 → 0 bps | LP_ABOVE_MAX, VOLATILITY_EXIT |
| 248 | [`0xa29b0b…`](https://lasna.reactscan.net/tx/0xa29b0b4ae842d2a7b56f54de9643aeafedbd8e70a1f28d8a938058f1d47d581c) | [`0xc00934…`](https://sepolia.basescan.org/tx/0xc009349d23f0eb91e9606b292df00795a4358e6ecc34ee74376d7edfdc86606d) | [`0x224af8…`](https://sepolia.basescan.org/tx/0x224af81702773c5f1ffd8b25ebfd06cb029a47d6a2ad86bce4825571178b7bb9) | [`0x1ee735…`](https://lasna.reactscan.net/tx/0x1ee735cdc3182f16282ecf84a134d6073adc6f798b3e01ad26c0bceaa5523294) | — | no_trade | 9544 → 0 bps | LP_ABOVE_MAX, VOLATILITY_EXIT |
| 249 | [`0x4e4aed…`](https://lasna.reactscan.net/tx/0x4e4aed4508ee2bc3ee743ca7bfdeb15d9ebcc277a1910f0a90324df534bdcd41) | [`0x6a8c95…`](https://sepolia.basescan.org/tx/0x6a8c95a610845f1a59e7f2b25d2dc732f83c7487535cd9439b42cd51ec935f50) | [`0x78f7bd…`](https://sepolia.basescan.org/tx/0x78f7bd076f1ffbfa255c14e2c0629d71cfc46b5a181e2a3b1f6d79dd1599f0b2) | [`0x55d306…`](https://lasna.reactscan.net/tx/0x55d30601fe426eb4fc0734e2b5dca410035e40feb28dd18c10a5fda8cb377995) | — | no_trade | 9671 → 0 bps | LP_ABOVE_MAX, VOLATILITY_EXIT |
| 250 | [`0xf4c112…`](https://lasna.reactscan.net/tx/0xf4c1124c73e81151ff68286758f27e0c782e1f3ccdcdd4094d0f96bd3318b40f) | [`0x91b988…`](https://sepolia.basescan.org/tx/0x91b9889171c69b552d93a9cd0ae68c3c95ea3ec11189a7c0cb4d7dcbb776061c) | [`0x6cb59a…`](https://sepolia.basescan.org/tx/0x6cb59a72987e46b664765a1930baac768935bb6bc5a3230d0becc299ebc8ebd8) | [`0xbb6a0d…`](https://lasna.reactscan.net/tx/0xbb6a0d8a8c8da9e659b27b837bf601d45935d49cba23edae2ade5916ca137e3e) | — | no_trade | 9562 → 0 bps | LP_ABOVE_MAX, VOLATILITY_EXIT |
| 251 | [`0x6a4099…`](https://lasna.reactscan.net/tx/0x6a409929b8923b624f777a39040daa0d66d183a1aa71e43d9ff934040bdc50a5) | [`0xbd10b8…`](https://sepolia.basescan.org/tx/0xbd10b8076da205154049fea108c6afe382ca2937e45b28371321f88ea4c02e6b) | [`0x1d39b1…`](https://sepolia.basescan.org/tx/0x1d39b1ba96bf2e7330d0c38a500608ed0dc34485500f8c956845db6b4010c0b8) | [`0x9a397e…`](https://lasna.reactscan.net/tx/0x9a397e9c3c486e445e804d14875f9b166236d75c008dd0a68a2a6e59dbdb88d9) | — | no_trade | 6720 → 0 bps | LP_ABOVE_MAX, VOLATILITY_EXIT |
| 252 | [`0x01e4a6…`](https://lasna.reactscan.net/tx/0x01e4a65b8b92c5db1132ec139865698ad649cd647d23cbbc649e71fbb26c4b2b) | [`0x5e2abe…`](https://sepolia.basescan.org/tx/0x5e2abeb3cb02fdcf8b51b84fe6ca749429311bc434bafbbeb4d28bb5c6d4b683) | [`0x37eb71…`](https://sepolia.basescan.org/tx/0x37eb71a4fe55b1379c4f87ead143f8d484ccee7aa590f4a0061bf15818b586d4) | [`0xe27ecd…`](https://lasna.reactscan.net/tx/0xe27ecdc56b7e440e6b34414a4d52abe8d02d64e04e4a1fd80f05f5d4f1583db2) | — | no_trade | 9599 → 0 bps | LP_ABOVE_MAX, VOLATILITY_EXIT |
| 253 | [`0xda0b1d…`](https://lasna.reactscan.net/tx/0xda0b1d4f359459315c6dcad9a6746ea54279914878be814a6b26e9eac3d5d128) | [`0xe1c87b…`](https://sepolia.basescan.org/tx/0xe1c87b5242f542df1d6a5a14308fc00b24c29789ebfbc403efb388d62103dbbd) | [`0x2d4e6c…`](https://sepolia.basescan.org/tx/0x2d4e6cec46ca2fd35b47d8bdf05ee369b3949a692ef818ad89ba022632443612) | [`0xd6c996…`](https://lasna.reactscan.net/tx/0xd6c996ec0752140c3070d63c6212270e01493d1fb4a4df8de22253de89f6801d) | — | no_trade | 9669 → 0 bps | LP_ABOVE_MAX, VOLATILITY_EXIT |
| 254 | [`0xd6a876…`](https://lasna.reactscan.net/tx/0xd6a87645251c3cca8656c79d050e0860d7b4bc49694ee04435b4af27ac66bb07) | [`0xc71fa9…`](https://sepolia.basescan.org/tx/0xc71fa9ec5c3cf2da6080a6549a46a2fc7b458c07b575a63201b7738b8b6164ad) | [`0x4aea75…`](https://sepolia.basescan.org/tx/0x4aea757111e901e44b8fab186a599462f124c928856c075b0fe10ac87edd3895) | [`0x614c93…`](https://lasna.reactscan.net/tx/0x614c931ca152512dd21b110288f07e92afe90ad00b58977094bd91c38a870c16) | — | no_trade | 9595 → 0 bps | LP_ABOVE_MAX, VOLATILITY_EXIT |
| 255 | [`0x921c41…`](https://lasna.reactscan.net/tx/0x921c412b1dba88834c446e65672c3b1d8f12cbb245e3add4d2c269f06a930287) | [`0xbc746f…`](https://sepolia.basescan.org/tx/0xbc746ff51091eb5aff76682242b2d881e898328c60c85632e4e613d98ed9efaa) | [`0xc517c8…`](https://sepolia.basescan.org/tx/0xc517c8d1beaca9c7d67de1c7940453d30b0d32c7024b91116ecf487a0e4098b3) | [`0xb0fc21…`](https://lasna.reactscan.net/tx/0xb0fc219ef3101cbe3a3120422f59f5570512b2013de89c0cdbd292c7bf96aace) | — | no_trade | 9538 → 0 bps | LP_ABOVE_MAX, VOLATILITY_EXIT |
| 256 | [`0x89e987…`](https://lasna.reactscan.net/tx/0x89e987ee4a334f31a760f3bddd2421bc2d3449e8a64540f87e98700867dcc513) | [`0xcf7965…`](https://sepolia.basescan.org/tx/0xcf79650ed817056228297b300d68a3c940a2653dfdcf64d6bb500c50655eca44) | [`0xb71e0b…`](https://sepolia.basescan.org/tx/0xb71e0be35547f9a1a2a08992c03a2ae71b442e66ff45ef3b73d825cd2eba9cb0) | [`0x795920…`](https://lasna.reactscan.net/tx/0x795920eb51930d523855d46a32f0875154eb72e48596a74acba4dc86f63ba9dd) | — | no_trade | 9553 → 0 bps | LP_ABOVE_MAX, VOLATILITY_EXIT |
| 257 | [`0xa5e76a…`](https://lasna.reactscan.net/tx/0xa5e76afe7d2f76eaf6ad923796cd929566d3d3e4058933225a1f94b89b02b686) | [`0x0b3b1d…`](https://sepolia.basescan.org/tx/0x0b3b1d06ef46ca8a3f02a4be7b8dbe94423b7b13ee55e5051baddf2e655cdefd) | [`0x14c569…`](https://sepolia.basescan.org/tx/0x14c5697644224d74e092eae4bc30a0e5a98ff851bf5a56037421f551938f9693) | [`0x24db52…`](https://lasna.reactscan.net/tx/0x24db524a942f70bb5dd7c03cecdce38f81f8ebe8ff12acc32f300c37fb1fabcb) | — | no_trade | 6814 → 0 bps | LP_ABOVE_MAX, VOLATILITY_EXIT |
| 293 | [`0x6399d9…`](https://lasna.reactscan.net/tx/0x6399d992274ebeb23840588a46231e0e58d016e1356c6f113384a8c84c790eda) | [`0x2f748c…`](https://sepolia.basescan.org/tx/0x2f748ca216cf3ec21bfae07811122405c0c0228e631b6a49ea41407000ea4026) | [`0xde8c81…`](https://sepolia.basescan.org/tx/0xde8c8146d922fbfdf5ea6c3e0c315adbbc1a1f37c70db3737711fa00346ee58a) | [`0x377d2e…`](https://lasna.reactscan.net/tx/0x377d2ee43d6db803c816053f9388b285d34ee0abc2c1853c46f2ffae257298dc) | [`0x377d2e…`](https://lasna.reactscan.net/tx/0x377d2ee43d6db803c816053f9388b285d34ee0abc2c1853c46f2ffae257298dc) | rejected | 9354 → — bps | CYCLE_MISMATCH |
| 303 | [`0xe8b4fc…`](https://lasna.reactscan.net/tx/0xe8b4fc28b06984da483458eb8714840cda09e41a1e9d381941cf3b0fb8b677dd) | [`0x508fbf…`](https://sepolia.basescan.org/tx/0x508fbf0b03620129574b0687391ef84811a6170f39381502dfa51b87d399e3f6) | [`0x5ddfed…`](https://sepolia.basescan.org/tx/0x5ddfed35cc47ed136ebe65f11234e357f65ae7899f6abe7bd8a1fbb4a30de524) | [`0xcb36c4…`](https://lasna.reactscan.net/tx/0xcb36c458bcf48625a2dc867513ea3d1fafd59b41de8d2603dad04ec63548c204) | — | no_trade | 9648 → 0 bps | LP_ABOVE_MAX, VOLATILITY_EXIT |
| 305 | [`0x699593…`](https://lasna.reactscan.net/tx/0x69959366f9d70968668b5acac000cdc6d287bc7ec223df59bd057ec62ae5707d) | [`0x1271a6…`](https://sepolia.basescan.org/tx/0x1271a6fa272534a718740d97ba14a8ad5dc8dd04a3114d6fb84d81c852c44be2) | [`0x231123…`](https://sepolia.basescan.org/tx/0x2311231efe1d342ca6ef26cf8deb9a765897b806114b749a1e53dd116b002c15) | [`0xa7f109…`](https://lasna.reactscan.net/tx/0xa7f109e301637f7b63f3f63677f43c2b6d4caca9277a97c11a13908802dba8ee) | — | no_trade | 9022 → 0 bps | LP_ABOVE_MAX, VOLATILITY_EXIT |
| 306 | [`0x475329…`](https://lasna.reactscan.net/tx/0x4753290ce4c230729f943b0c32590f1bb4f4d6fe67df5d5fcb129441cfc24892) | [`0xd4b636…`](https://sepolia.basescan.org/tx/0xd4b636bcb829d8c401362e63d6d3eb16e91bdf79ddad0e41878755785a8ac9c1) | [`0x146eec…`](https://sepolia.basescan.org/tx/0x146eec970397eca8917a4e57bc76bea8fa7839df6bcc5338b34df91704fb9d8d) | [`0x0b2588…`](https://lasna.reactscan.net/tx/0x0b25881acf89b7e288cd5973758697ebbb844573ce89c751c773b043c9ff6629) | — | no_trade | 9304 → 0 bps | LP_ABOVE_MAX, VOLATILITY_EXIT |
| 307 | [`0xf34d25…`](https://lasna.reactscan.net/tx/0xf34d252d6906f0a6ccb5b1d8b0e74588e4dc8d8befd768d48f17791bb366994b) | [`0xc53317…`](https://sepolia.basescan.org/tx/0xc5331775e008b86906e8fedafefa06c5f63438765fdd7e1bd1b946686ba9c2a5) | [`0x3cdbd9…`](https://sepolia.basescan.org/tx/0x3cdbd9aa8e173a129f896e0ec234eeb657ddacf06cadf0ab126e15a070630111) | [`0x2c5ce4…`](https://lasna.reactscan.net/tx/0x2c5ce4114a8b8978b19ac441ee58b6fdeda9f982d7e379eee6949ad6d8504d31) | — | no_trade | 9304 → 0 bps | LP_ABOVE_MAX, ECONOMIC_VETO |
| 308 | [`0xf6462e…`](https://lasna.reactscan.net/tx/0xf6462e6b76e6af51c4ebbb051ed2d8d856547d2cec08a6de999a078fd985ce65) | [`0xca0de2…`](https://sepolia.basescan.org/tx/0xca0de2c5310ed89b1a3eab808e2eaf431d0a56a7ae783c0fbfd29858b1bdf7fa) | [`0xd5d5e9…`](https://sepolia.basescan.org/tx/0xd5d5e9067e064e7a8d4970187d9806a4f68c5ece94c3d10d7f9ed1e0b323919e) | [`0x3f8bf9…`](https://lasna.reactscan.net/tx/0x3f8bf936951a07976ce56c4ca60d1a44fe8f085c51f3ee73f51d9cc7a4c4f031) | — | no_trade | 9302 → 0 bps | LP_ABOVE_MAX, ECONOMIC_VETO |
| 317 | [`0x8ecabd…`](https://lasna.reactscan.net/tx/0x8ecabd74f46e259e1923eb1aa4a486f859d5caff87715f4d3c94df88ca70f6a2) | [`0x31da51…`](https://sepolia.basescan.org/tx/0x31da51fff28a0b1ecc1d7590118ff4ceb2167f05927a5c532c51b8d8b0e41982) | [`0xed406c…`](https://sepolia.basescan.org/tx/0xed406c1d55ed036ef154085f49d41b520f996f2f578a1433c2af6f4a46cd228f) | [`0x5083ae…`](https://lasna.reactscan.net/tx/0x5083ae1beafa115593c946aca7c2eb635811d8e9f312f7337efc69b2b15046a6) | — | no_trade | 3451 → 0 bps | ECONOMIC_VETO |
| 318 | [`0xb6ab4f…`](https://lasna.reactscan.net/tx/0xb6ab4fa98d9e7b246d2965ae049d743f92ed26e9afc1891be9ed2d7ad048c19f) | [`0x456529…`](https://sepolia.basescan.org/tx/0x456529ac498b85317a35fd7141d8a211e1910be887f1bafffa0b3a498697a5a5) | [`0xb6130d…`](https://sepolia.basescan.org/tx/0xb6130d3b5f8bbccba0f3ce69b77175f06bfd45b81bca4490bfc66e7f92a45797) | [`0xf45490…`](https://lasna.reactscan.net/tx/0xf454904fd0bd1cd3d587c4bf07dbe3ea529c5e927174cafef6bf1ca381c2cdd1) | — | no_trade | 7145 → 0 bps | LP_ABOVE_MAX, ECONOMIC_VETO |
| 319 | [`0x1fbb6f…`](https://lasna.reactscan.net/tx/0x1fbb6f25236fb1e9a9d67e4eb806c235d57cdedb23857e5d75c6e22b538e071b) | [`0x748f90…`](https://sepolia.basescan.org/tx/0x748f90a3a9c9e1f94d858769e29dcf1c2ff5331e6866f094a76fc43287dda721) | [`0x83d6ca…`](https://sepolia.basescan.org/tx/0x83d6cacfaf03b038cd3a8fc52733f3a1cdad1ecf5de7a7c0c116b6ae23530ff8) | [`0x7bbf05…`](https://lasna.reactscan.net/tx/0x7bbf0582d74147e69a3afc0b0ad73be90a7f3e6f10ee954b5ae127be0bda9dcc) | — | no_trade | 4950 → 0 bps | LP_ABOVE_MAX, ECONOMIC_VETO |
| 320 | [`0xc99958…`](https://lasna.reactscan.net/tx/0xc9995830a3b47fd3800524c0cb1b58ceb6e72d2eaf48651a8aaa07c985e89918) | [`0xfd7592…`](https://sepolia.basescan.org/tx/0xfd75926217c4cf64d841b392cc1e46b9d920631a2c7707d36e300f05d5547b65) | [`0xe2fe7d…`](https://sepolia.basescan.org/tx/0xe2fe7df0b372f1c3d678407086ef87560bfd773098de7bc49be3259eb78a960c) | [`0xceddc8…`](https://lasna.reactscan.net/tx/0xceddc818788d10b66d1828024b64cd2b9ee3bcfd66c294f173f6fad18b46f39f) | — | no_trade | 7961 → 0 bps | LP_ABOVE_MAX, ECONOMIC_VETO |
| 321 | [`0x0cbd7d…`](https://lasna.reactscan.net/tx/0x0cbd7df1c7c488a3af743fbd6a5578aaabe8299ade89264947f62ee667e1daac) | [`0xa8e9f8…`](https://sepolia.basescan.org/tx/0xa8e9f8dc3e7642cc4f410bd275042e1f66ba4c82574daa121717070c1d77cf38) | [`0x977582…`](https://sepolia.basescan.org/tx/0x9775823bac7186a6acaa57d2f532d0f2ac19999261caf95ea356de3b23d5cec0) | [`0x07f154…`](https://lasna.reactscan.net/tx/0x07f154a0f410443915a624c38a7206d5294fea0f8e8508d35c57926988c23de1) | — | no_trade | 3347 → 0 bps | ECONOMIC_VETO |
| 322 | [`0x4b39c3…`](https://lasna.reactscan.net/tx/0x4b39c39ec55b979239cef7767800987b3bff463322c43d6f2c6efd4f5378b9f2) | [`0x20f8df…`](https://sepolia.basescan.org/tx/0x20f8dffc8e0d6a96fa73949c2c1f81ce48513bbdb1ff328b2ecc60a77fca3490) | [`0xcfdeef…`](https://sepolia.basescan.org/tx/0xcfdeef8b5f6b4c4d055ac6b0e73d27315fb3afe501e075a701a7315f1290a9bf) | [`0x0996d1…`](https://lasna.reactscan.net/tx/0x0996d1dd0e850a20b6d0811f2b3ec0b1ac89d3bae77fd3aae4bf74253cc1c45f) | — | no_trade | 2685 → 0 bps | ECONOMIC_VETO |
| 323 | [`0xb98848…`](https://lasna.reactscan.net/tx/0xb98848d894c67ebf869f3092c47bb9cd3fced211d8b97b4b1ab1b930910f900e) | [`0xf3c1dd…`](https://sepolia.basescan.org/tx/0xf3c1dd8c91a238f7855ccd748f89b5bc23bebd97e02c72db643fa6da69098002) | [`0x563e45…`](https://sepolia.basescan.org/tx/0x563e456614caf75fafcf7223132c54ef4cc74527b8261d79c1d95cb99c2f56a9) | [`0xf3f390…`](https://lasna.reactscan.net/tx/0xf3f390ea48af2fb4dfc1201002f54854d55c5ee34ef5c55190a7b7cdc02cb1b7) | — | no_trade | 2156 → 0 bps | ECONOMIC_VETO |
| 324 | [`0xe9048d…`](https://lasna.reactscan.net/tx/0xe9048d17ea77a0c5f2631116123072b7f03390dd31f71b6d6aeb52aee61e8294) | [`0xb9ce05…`](https://sepolia.basescan.org/tx/0xb9ce0545399103476ae029dd9b6c7adf3869feff435b821c2bf09f507ed8bf2e) | [`0xfdc3fe…`](https://sepolia.basescan.org/tx/0xfdc3fe032b65120f43b84a414505df6bd3f3d106f44548bdfc0e464b6227609a) | [`0x10b478…`](https://lasna.reactscan.net/tx/0x10b4782472b403f0ab53cdcfdda1a6348319a77a74da36ff89aa9784409b4f52) | — | no_trade | 1805 → 0 bps | ECONOMIC_VETO |
| 325 | [`0x5390ea…`](https://lasna.reactscan.net/tx/0x5390eaeb78145a981110cce45f710b3dd1bffe903d322f63c350c5715cfb153f) | [`0xad28d1…`](https://sepolia.basescan.org/tx/0xad28d12ef98dce60d899fe365d21c956950e83819d5889b09df5cfe5f5924506) | [`0x9e62a3…`](https://sepolia.basescan.org/tx/0x9e62a3c7183af8ea3a397aa701288af1628a76c42fcc8ae635dd72a10fd95abf) | [`0x4fa9f6…`](https://lasna.reactscan.net/tx/0x4fa9f6aed8d864d0779e485674d18dbb8e7c25f6cb8d0ade4ddc762811b29484) | — | no_trade | 2036 → 0 bps | ECONOMIC_VETO |
| 326 | [`0x0d7091…`](https://lasna.reactscan.net/tx/0x0d7091e352b2b529e9c24b82ba707f955adce9d72740112d5402af684438a566) | [`0x5cdd2d…`](https://sepolia.basescan.org/tx/0x5cdd2d5c146ff16ff05d2197b9899403dac3ec014731fa3f264e9e51d167ea75) | [`0xc998ed…`](https://sepolia.basescan.org/tx/0xc998edc52efefbcf4a1a6a8ee6d01dc1afa22219d14c5a097c876d608cad3ca7) | [`0x530421…`](https://lasna.reactscan.net/tx/0x5304211d717bd15fc2bafa25ea410083f0e7edcd28d5edef851c29958d8d4cf7) | — | no_trade | 7518 → 0 bps | LP_ABOVE_MAX, ECONOMIC_VETO |
| 327 | [`0x0266b6…`](https://lasna.reactscan.net/tx/0x0266b6c21b914378a13584a00a02cf4e0c6d47f6068e6a8560acd59feeb93b92) | [`0xad8b6a…`](https://sepolia.basescan.org/tx/0xad8b6a88a252dd4dda6604c94423e39d834f890a394ad3a9a8727adf0d2184c0) | [`0x6a9765…`](https://sepolia.basescan.org/tx/0x6a9765b0990da92f007a11b2f8af680af4874ebe3e02d4774f03671a1edbd165) | [`0xd146e5…`](https://lasna.reactscan.net/tx/0xd146e5ad00e52553ec86df75379bb0e6655773721c5f421dc8bbcf2715c79d18) | — | no_trade | 5825 → 0 bps | LP_ABOVE_MAX, ECONOMIC_VETO |
| 328 | [`0x11f139…`](https://lasna.reactscan.net/tx/0x11f1393023d2a2da6eb5e97dd47977a3dd6a61246804bdc229bbbd7fabc07b5c) | [`0x6befc9…`](https://sepolia.basescan.org/tx/0x6befc989b9b7e3871cb85a533ad474fa9edf2f516a72f8ad0579716503eb4026) | [`0xeab162…`](https://sepolia.basescan.org/tx/0xeab162c4f11775308c315a57477242d81d350b8a23f600f9e27fe2d991ffaffb) | [`0xdf7e2e…`](https://lasna.reactscan.net/tx/0xdf7e2ef7faa1b7e8da2b4756ac130ceaa94275368cd56adb9cdd3e9026db1520) | — | no_trade | 6213 → 0 bps | LP_ABOVE_MAX, ECONOMIC_VETO |
| 330 | [`0x4770a3…`](https://lasna.reactscan.net/tx/0x4770a3306b5d9444d3e0ac31e8d2e4e6211d68ce49f2dac1bfb85ad268d030bd) | [`0xd92c47…`](https://sepolia.basescan.org/tx/0xd92c472d7c1835fa80efa3372bf49d0780138d49e9e33bae5a06bcf8f3316875) | [`0x9de05d…`](https://sepolia.basescan.org/tx/0x9de05d4d3c5bac29620a8bf38fd0612195016471de90d12a3dd88a45ff10e446) | [`0x96e2eb…`](https://lasna.reactscan.net/tx/0x96e2eba23fe0c920deeda3de4f9a5de5baa29eed59c786d91b7d965f87ae9924) | [`0x96e2eb…`](https://lasna.reactscan.net/tx/0x96e2eba23fe0c920deeda3de4f9a5de5baa29eed59c786d91b7d965f87ae9924) | rejected | 9774 → — bps | CYCLE_MISMATCH |
| 332 | [`0xe611b4…`](https://lasna.reactscan.net/tx/0xe611b4b98045237918110e3eb319e291f6c56245c282220b3f36cfe2c875fad4) | [`0xd36cfe…`](https://sepolia.basescan.org/tx/0xd36cfe0c58d765bdb4e6fa4e33e900d4f4847dc4a42f1420b9659ebb2f68e3ac) | [`0x7d4596…`](https://sepolia.basescan.org/tx/0x7d4596cd82339537b707284eae2e9b4c7b19362a7ff0ffb9852f6ce21a6d85f7) | [`0xfe8c50…`](https://lasna.reactscan.net/tx/0xfe8c5054e1262e1417e5a2ac323cbac7eee032d371aad2599870708cf8b524f3) | — | no_trade | 9666 → 0 bps | LP_ABOVE_MAX, ECONOMIC_VETO |
| 333 | [`0x064451…`](https://lasna.reactscan.net/tx/0x0644515de49c3a0758b8d702272875537f8b22b2a07dc50e114b8deadd5498b7) | [`0xf1ffb3…`](https://sepolia.basescan.org/tx/0xf1ffb3810cdcd196b5cf5ff1e6f6cd0389815c69378f54790f401dd0e92d52f4) | [`0x2bb44f…`](https://sepolia.basescan.org/tx/0x2bb44f92b88b47fc0dffd3a82614f1ed22753dc1867615df7210f18edc7bb570) | [`0x9d2210…`](https://lasna.reactscan.net/tx/0x9d2210434fcd2c63dd8afcd86b5da358b6c55d59db3cd52dd625f34b17dc1ec8) | — | no_trade | 9448 → 0 bps | LP_ABOVE_MAX, ECONOMIC_VETO |
| 334 | [`0x1813ff…`](https://lasna.reactscan.net/tx/0x1813ff225a3005e99945d4ada5bb45b5a583c53e5e74ca1cf73769639beac2bd) | [`0xeea11c…`](https://sepolia.basescan.org/tx/0xeea11cdf7fbaa4b392b805b96e17cc70193a4826788acb42c04bb2bf242a4f5f) | [`0xd567a5…`](https://sepolia.basescan.org/tx/0xd567a53abe59dd469ee612a8d98c2dd81eddbc10ef3b8436bd1309bbb6d3393b) | [`0x403f4b…`](https://lasna.reactscan.net/tx/0x403f4be9fffd08c91689f41f67a06abe659928d9f4b4cbdeb488398d2c2fecda) | — | no_trade | 4165 → 0 bps | LP_ABOVE_MAX, ECONOMIC_VETO |
| 335 | [`0x1399ce…`](https://lasna.reactscan.net/tx/0x1399cebfcb2650f66be1956484ed287f3276d8f552db7efa86a3bec88b4d4627) | [`0x2dd479…`](https://sepolia.basescan.org/tx/0x2dd479ee3fbc439d450889784a9142fa8b673fd0d07d3a9709b80f8e119edba7) | [`0x0fb350…`](https://sepolia.basescan.org/tx/0x0fb3504b9b266ee8725303b031841112cd666dc1e59ca99860f994912d80ec86) | [`0x65f5e9…`](https://lasna.reactscan.net/tx/0x65f5e9a101075e8217d2a46ecd9363e0226e4876e0241b1880bf9d785279045c) | — | no_trade | 9824 → 0 bps | LP_ABOVE_MAX, ECONOMIC_VETO |
| 336 | [`0xa1cf7d…`](https://lasna.reactscan.net/tx/0xa1cf7d9b1d9ecb1c5d4a50253d02f6ac585b12edf49fa296fc89feadb5f1d97c) | [`0x7759f1…`](https://sepolia.basescan.org/tx/0x7759f13f6d786a0ac1c36d8fdc7197ae505f3bf30c7e450b9b43336023eb2d08) | [`0xd20d40…`](https://sepolia.basescan.org/tx/0xd20d400b0eb8bdb31d0732cf0c4ce443ec8ec29ae68e7c522f9d94f6138265cc) | [`0x0eaa8c…`](https://lasna.reactscan.net/tx/0x0eaa8cbc40e9279abb79e5ff6dc5b8ec36c6d62725184d60f243b612a9d86193) | — | no_trade | 9022 → 0 bps | LP_ABOVE_MAX, ECONOMIC_VETO |
| 337 | [`0x104eb2…`](https://lasna.reactscan.net/tx/0x104eb24009c15321522f0fc26ff95ca89ca1d4b587e8d0625124dd0c11059b28) | [`0xedbf0a…`](https://sepolia.basescan.org/tx/0xedbf0ae4fbfd2afe858c7f04e5f66b37de560a7a31c65bc7ea3d706e87c53f3c) | [`0xa3d961…`](https://sepolia.basescan.org/tx/0xa3d9615c023048b10600565ad290fef7ba508cae5a857fcf53e7a5563dd15563) | [`0xcdd53d…`](https://lasna.reactscan.net/tx/0xcdd53d3bd3514c7c3a9d2c635a0a7e4de4219830bca28363dac5779733820044) | — | no_trade | 9850 → 0 bps | LP_ABOVE_MAX, ECONOMIC_VETO |
| 338 | [`0x4ff142…`](https://lasna.reactscan.net/tx/0x4ff1421a200c0a81d78415de69db652e8dddcbbd7c9e2d1b19a70c772f627fa0) | [`0x86722a…`](https://sepolia.basescan.org/tx/0x86722a52253773b96817c8850d9f7f47ff5fbbd3170157cac10acf14dee94878) | [`0x5eaaad…`](https://sepolia.basescan.org/tx/0x5eaaad3576ea4879e12fd8e79b6252d14450750e1f1fbcbe92ece2f2271e23c8) | [`0x9266e6…`](https://lasna.reactscan.net/tx/0x9266e6763f5e5f3dcbf93f6bd533057c7b059f7dfcfe83f649fd53778a2e10ae) | — | no_trade | 9862 → 0 bps | LP_ABOVE_MAX, ECONOMIC_VETO |
| 339 | [`0xe392ba…`](https://lasna.reactscan.net/tx/0xe392baf0e9a0a3d67f79918c7939c3913d556c0c01da1b142dcccb7d2179fa0f) | [`0x1fb329…`](https://sepolia.basescan.org/tx/0x1fb3292eb0ec0b849bec4a1dc3d7e672cb244acf924227848a4392638b1c37c0) | [`0x33c9c6…`](https://sepolia.basescan.org/tx/0x33c9c6529a0ff8f97e015ff6dd7a38063fc774b27a22e5a487346296313d0f24) | [`0x137f68…`](https://lasna.reactscan.net/tx/0x137f68b9c180d96d305305770106d2da16544fd3c606f3a6d120e4c309a550d0) | — | no_trade | 9844 → 0 bps | LP_ABOVE_MAX, ECONOMIC_VETO |
| 340 | [`0xf226bf…`](https://lasna.reactscan.net/tx/0xf226bffd38c9d7dbde38d688a11191db9e8231469222e02c636325a1a2f8a7ef) | [`0xa7b78e…`](https://sepolia.basescan.org/tx/0xa7b78efb861e2827ba6abbd43c7dc34280e954af4cae2c6c5d6784a6f02d8cb0) | [`0x3bb9f4…`](https://sepolia.basescan.org/tx/0x3bb9f4a09c043886b0e29857ed5955be7f9fd8b87c5f320cdb2c3b51433801b7) | [`0xf848f9…`](https://lasna.reactscan.net/tx/0xf848f99449cbfb8258e7f7cfaa24781bc3bac9fbd45c0b899b5b5fdff34912e0) | — | no_trade | 9861 → 0 bps | LP_ABOVE_MAX, ECONOMIC_VETO |
| 341 | [`0x5559df…`](https://lasna.reactscan.net/tx/0x5559dff47e8c04a5d510cd8d31328b417495f124ac5fa7b895f0213d35c0d26d) | [`0x4ff631…`](https://sepolia.basescan.org/tx/0x4ff63144670095cccbd8643a752a0330b999f3e9b00e41e54ce8d07395e7ec8d) | [`0x52d748…`](https://sepolia.basescan.org/tx/0x52d748ded331568c664040636e09fb2638e800ee5170533b4ca3e7bccba2393f) | [`0x5feb16…`](https://lasna.reactscan.net/tx/0x5feb1676c7030ae01afff31f9277673297bf716943f8f1d9d0baec519a4010db) | — | no_trade | 9586 → 0 bps | LP_ABOVE_MAX, ECONOMIC_VETO |
| 342 | [`0x6deca3…`](https://lasna.reactscan.net/tx/0x6deca31b7eae2daaf60cbcaf6b88028e97914bfd6823383900ecee1dddee4250) | [`0x8cc66e…`](https://sepolia.basescan.org/tx/0x8cc66ecaa369ba005a6ab8f4efad8ed64b08135dd27cc788d0e158dabc54d33e) | [`0x9e247b…`](https://sepolia.basescan.org/tx/0x9e247bac32b4fd7fcf692c2299fcc5f498e036b96d8b212f508330cd6ba901f0) | [`0xb4e5c5…`](https://lasna.reactscan.net/tx/0xb4e5c5168944a93503e45c75f621a91f8fba7b246d440882996c84cd1c0b74f1) | — | no_trade | 9559 → 0 bps | LP_ABOVE_MAX, ECONOMIC_VETO |
| 344 | [`0xa6ec25…`](https://lasna.reactscan.net/tx/0xa6ec251a75cf9de323f87cb916124e474d23358626c376ddb09c2fc9e3d24644) | [`0xac8104…`](https://sepolia.basescan.org/tx/0xac8104c8cf3e1591b47a6e44b354356671f62747b8e90d5e845b65221931ac18) | [`0x316d9d…`](https://sepolia.basescan.org/tx/0x316d9dd2b65f0acff9204d6a3fa8852d05290cbe51ce53a194fcedb0039d4bd3) | [`0x29db78…`](https://lasna.reactscan.net/tx/0x29db7886aa3c4a9f6e1a1bc0d4d1f7a352102f465037d500738cfe99e6ff74c4) | — | no_trade | 9687 → 0 bps | LP_ABOVE_MAX, ECONOMIC_VETO |
| 345 | [`0x755164…`](https://lasna.reactscan.net/tx/0x755164051f8c0c6d0b3c1fca5b154732407d50dd777a22b7d662e0df40016f73) | [`0xb6f61d…`](https://sepolia.basescan.org/tx/0xb6f61dfe687f509132548078ba174b2b364ca33ed7ff06282543f23403843b61) | [`0xbace4c…`](https://sepolia.basescan.org/tx/0xbace4c58c0994fb7f5ae9bc3bc3bf45ec805e09cfc82da6a7688dfae85dc2576) | [`0xf71e9a…`](https://lasna.reactscan.net/tx/0xf71e9ac35bb84b2261c3ec741f9beed4a4005846778e32e8df572d49d3f43f69) | — | no_trade | 9814 → 0 bps | LP_ABOVE_MAX, ECONOMIC_VETO |
| 346 | [`0x902dc9…`](https://lasna.reactscan.net/tx/0x902dc9076c90c92383377642bb57e12f626a22d1dcb0b51fc6a786200de67bd2) | [`0xda81e1…`](https://sepolia.basescan.org/tx/0xda81e12a6dc0f08261dfc9f45c4eb1d0e0fc122bb6346d0eaaa0c8bc59bddeab) | [`0x488515…`](https://sepolia.basescan.org/tx/0x488515f3b5938afb4966d948c038af2a44f14cc9b491faa2190a42090ba8ad75) | [`0x21c106…`](https://lasna.reactscan.net/tx/0x21c106b89143cd2037377958c840c2cac79a0df4ec6f0843c81ce152a2eab850) | — | no_trade | 9897 → 0 bps | LP_ABOVE_MAX, ECONOMIC_VETO |
| 347 | [`0x1170b4…`](https://lasna.reactscan.net/tx/0x1170b4c5ac6cee92b63d9913c1cf6cb7acb1eb68eb8cda31a8085584c1fd6387) | [`0x727ad0…`](https://sepolia.basescan.org/tx/0x727ad03e8db6280ef3797ef707543f9ea34b26524c61a45279288b634ca8f176) | [`0xcf7db1…`](https://sepolia.basescan.org/tx/0xcf7db185255bf614b6d0048872577613ba8a11cd31449d5927938d5721bf2434) | [`0xbe28bf…`](https://lasna.reactscan.net/tx/0xbe28bf0d473c99059c9ce83665227bffad582e15cd0e8c68207360f34f67aa9b) | — | no_trade | 9898 → 0 bps | LP_ABOVE_MAX, ECONOMIC_VETO |
| 348 | [`0x902a7e…`](https://lasna.reactscan.net/tx/0x902a7e8cddc627e9404d2d6c2d1c1129cdb1ce83a1cbf281a67d77daf2ba9e30) | [`0x121484…`](https://sepolia.basescan.org/tx/0x121484fe603e70f7dc153f8efb3885f9f44b4cf7961b7eed783f3de959a497fd) | [`0xa79511…`](https://sepolia.basescan.org/tx/0xa795116a187fdb35a7ea18ef817569ccd4570857dc78ab9ef3a1267e81fa1ea6) | [`0x6d42c7…`](https://lasna.reactscan.net/tx/0x6d42c70817e15d2008ab5efc71083915eb2b6419a7647071cc1b7833447e17de) | — | no_trade | 1646 → 0 bps | ECONOMIC_VETO |
| 349 | [`0x19252d…`](https://lasna.reactscan.net/tx/0x19252d7771e1809e7b47bc5e6a952589cf1fc898c9840a0a8e442a2bc78d2c1c) | [`0x0340d8…`](https://sepolia.basescan.org/tx/0x0340d860a68a1b250cef592d312b1c8571708cb1098b24e2b7b5a7a495fa4387) | [`0xec43ee…`](https://sepolia.basescan.org/tx/0xec43eedd9dbd9e98c741f08f6c6cf1d856c40d551cec0fb8e8feb34c03ae135a) | [`0xc0866c…`](https://lasna.reactscan.net/tx/0xc0866cd303bf927d8f520dd9f52b95e4fcee397a9f290943012af6892de04c9b) | — | no_trade | 9903 → 0 bps | LP_ABOVE_MAX, ECONOMIC_VETO |
| 350 | [`0x4bf378…`](https://lasna.reactscan.net/tx/0x4bf378ede7d0f5aba41f0fb41879370424f588df08f178a4a6403f184b4e79b4) | [`0x15a1af…`](https://sepolia.basescan.org/tx/0x15a1afb32cc52007a0fe6678abb78f2a02916397feb61c85f7ab548ca6f87d66) | [`0x5e8b58…`](https://sepolia.basescan.org/tx/0x5e8b58e2398b93b8575a42d3da50951b16033544ff694b5588d5d1eb345ef118) | [`0xdd86ee…`](https://lasna.reactscan.net/tx/0xdd86eee6d6185be673bf1d4161733f109f5bf2771b4e0d482c55d9f27667eac3) | — | no_trade | 8974 → 0 bps | LP_ABOVE_MAX, ECONOMIC_VETO |
| 351 | [`0xbe8209…`](https://lasna.reactscan.net/tx/0xbe82096d794bc5f9ea81de94a8d0e6f9b2a9b4df5d5a6ebea252c3534a60fb8b) | [`0xba1f03…`](https://sepolia.basescan.org/tx/0xba1f03ce4c5ec7fff91771fd00df1d2dcbd12b18fae5bf9a99122332b8caa486) | [`0x1b19c5…`](https://sepolia.basescan.org/tx/0x1b19c5649c7080a8e47b5bcf1c42a325c8164cb39e608a66151a5f8c4ca1aa3b) | [`0xacbf75…`](https://lasna.reactscan.net/tx/0xacbf755f4336f6ce55a3f4e509e3a17f49be808b690cf04687242076b06b41ef) | — | no_trade | 9334 → 0 bps | LP_ABOVE_MAX, ECONOMIC_VETO |
| 352 | [`0x4bbd3e…`](https://lasna.reactscan.net/tx/0x4bbd3eb97dcffd2236415c1b3a74155268d38ec7653db47f4d2b369c497fb6f3) | [`0x30775d…`](https://sepolia.basescan.org/tx/0x30775d33b930c91dce24e2990f532ff3b838fe97ec0cf30206b5a6f8154be578) | [`0x7475f4…`](https://sepolia.basescan.org/tx/0x7475f47c6feceb0af050c1668f0680ce6cdc6889bf5989da7aa03e0d351a5836) | [`0x52a229…`](https://lasna.reactscan.net/tx/0x52a22962ef93792fcaf8e5176f8152b5b70ecfb6089d0c9c764dfa5f1934fd99) | — | no_trade | 8202 → 0 bps | LP_ABOVE_MAX, ECONOMIC_VETO |
| 397 | [`0xc07eab…`](https://lasna.reactscan.net/tx/0xc07eab7bd1b868765c23c17d85d5738f376a5a6b25f6fe01a2d58d45eec2fd5f) | [`0x4a81f8…`](https://sepolia.basescan.org/tx/0x4a81f8816c44c6dc6da7c7c78198e42313567009c2ac33870b113f8d1d3799d8) | [`0xc57c68…`](https://sepolia.basescan.org/tx/0xc57c687373e13920cf24ae913a225670602685fddf4d7cbe38fc8537a66317e7) | [`0xfde710…`](https://lasna.reactscan.net/tx/0xfde710d83e7fa0f7cd7dbb1a0e8eb4ff87d4a67c45c1d9672b1daeefc017dd45) | — | no_trade | 1936 → 0 bps | ECONOMIC_VETO |
| 398 | [`0x21d72b…`](https://lasna.reactscan.net/tx/0x21d72bd12df4527eae735a85b5b1c6e52bd2b70d5932e38bea8651477cf11aa3) | [`0x85d304…`](https://sepolia.basescan.org/tx/0x85d304930b8065d2de23110e995e6dc1fc70348a055cefa6b3a1b975ffa0c3d1) | [`0x01e6c8…`](https://sepolia.basescan.org/tx/0x01e6c8d2d7832ab29bb51490945df3620646c6719bc44a22a6f9dcaa0c57bb7f) | [`0xe97b51…`](https://lasna.reactscan.net/tx/0xe97b518e23ec0e728735232dba056664dfb380207ca4830d96c9e1fd329aa028) | — | no_trade | 1817 → 0 bps | ECONOMIC_VETO |
| 399 | [`0xa7e51d…`](https://lasna.reactscan.net/tx/0xa7e51d2370a50646cfd84fc31fe2d4464d8f5f74306c905bafd6c04928282387) | [`0x3af55f…`](https://sepolia.basescan.org/tx/0x3af55ff3c95018d3fd0ef0fab2acbc4f0c7b6e0391d56f01c3408f8e3c6c796a) | [`0x023a20…`](https://sepolia.basescan.org/tx/0x023a202e3eff489fb722cf238e596b15b26d7819ef211e2af762f19fcdf4e81a) | [`0xde68fe…`](https://lasna.reactscan.net/tx/0xde68fefc0862be2af9190906c6bec12e04dd232a4f322740be3277b3f3c7489a) | — | no_trade | 4343 → 0 bps | LP_ABOVE_MAX, ECONOMIC_VETO |
| 400 | [`0x918f5a…`](https://lasna.reactscan.net/tx/0x918f5aa67fec917b245d8d45d0173c90230420804fab309628c48cf9d644f0e8) | [`0x13f311…`](https://sepolia.basescan.org/tx/0x13f311bebd8982ab3bd64c0263d662a72a683eda6388ff0b45102867cf121eca) | [`0x9bdaf3…`](https://sepolia.basescan.org/tx/0x9bdaf3210964ad2b20101ac324e366791ba6a69a1173ec5479cacc2f368c7a24) | [`0x9e734b…`](https://lasna.reactscan.net/tx/0x9e734b6f3a317d638990b0d41526130650719337acf537d946740dad8e12eb0d) | — | no_trade | 3579 → 0 bps | ECONOMIC_VETO |
| 401 | [`0xb388c8…`](https://lasna.reactscan.net/tx/0xb388c8bec445aa821fe9baa40bb25865ad24a54a7327bf3449650d85b03e6ad6) | [`0x9cefa0…`](https://sepolia.basescan.org/tx/0x9cefa0c9837a1b0d7194789b95c15127c8efa3b4771210cdc4342d1969d11470) | [`0xc6881f…`](https://sepolia.basescan.org/tx/0xc6881f5ac724541bd6124888d782f5d40a22caf31c9475ca61652f8495b9b1e1) | [`0xeb621d…`](https://lasna.reactscan.net/tx/0xeb621da85ba4ef67e69faabf16c636b69833fb829dd05a29c985092ef2eebb6a) | — | no_trade | 4795 → 0 bps | LP_ABOVE_MAX, ECONOMIC_VETO |
| 402 | [`0x77a4ae…`](https://lasna.reactscan.net/tx/0x77a4aece790ea4b5cc1ba297f2b33c9807d00f07f9bd9cdc79e4c0262c47ac73) | [`0xccc627…`](https://sepolia.basescan.org/tx/0xccc627cba0835012bae3f5dc6caea61329fdd6ee24980675683c993a10742e22) | [`0x2643f6…`](https://sepolia.basescan.org/tx/0x2643f63ceff70d4be1c7bed5f6c225ebce42154489a751cb7b9e00c91ed23478) | [`0x175b89…`](https://lasna.reactscan.net/tx/0x175b899a90ae422eabc2b3962edde3a392d7bbd473f306ee38aba7801d8e2258) | — | no_trade | 3113 → 0 bps | ECONOMIC_VETO |
| 403 | [`0xb38aa5…`](https://lasna.reactscan.net/tx/0xb38aa51aaaa1638cea765490c740fcd223b4d6ef979a49d0eb903d5919221ae6) | [`0x4bee6f…`](https://sepolia.basescan.org/tx/0x4bee6f7b33e59e5cad94461257a8e223328c29bc0a8ee6a8ba33843976333303) | [`0x60348d…`](https://sepolia.basescan.org/tx/0x60348de00d1f7bbf0dbb72dc5dd9a3ea75770442846fa7715f1f4001d993b792) | [`0xdd8e5a…`](https://lasna.reactscan.net/tx/0xdd8e5abc4414448f477b7da1e9fdccb1b48413c47b31aaf156f9c4a0cdbe199d) | — | no_trade | 6332 → 0 bps | LP_ABOVE_MAX, ECONOMIC_VETO |
| 404 | [`0x28538f…`](https://lasna.reactscan.net/tx/0x28538fcc8dc2924b6c28719bd0523f317228ef063cfaeef92c0d37f34a6b4bf5) | [`0xd5ef29…`](https://sepolia.basescan.org/tx/0xd5ef2979407c4691a0b11eb3cf8c1246846915875d864a540339f26bbf830ea6) | [`0x529302…`](https://sepolia.basescan.org/tx/0x529302d2192af40c29273cfeec2421233cf2cde4dc8ca743516e01c2885dc636) | [`0xbbe2da…`](https://lasna.reactscan.net/tx/0xbbe2da965f2557491c52c8a0286b60fbc335241803523d96a84918dccfff0a7f) | — | no_trade | 4686 → 0 bps | LP_ABOVE_MAX, ECONOMIC_VETO |
| 405 | [`0x96d936…`](https://lasna.reactscan.net/tx/0x96d936c5c6ed9f20721b6a5dbbb2899fa7ea0e82292aa86a2fb7701ffec1bbca) | [`0x6bcdbe…`](https://sepolia.basescan.org/tx/0x6bcdbecd99aa2398bee8ff6e8447a2b361cea70a48502974437eb55b65d983a4) | [`0x606e9b…`](https://sepolia.basescan.org/tx/0x606e9b133ffa079128793fbb48677baca34d5ed8e22a03af8a73b829e4f7135c) | [`0x175885…`](https://lasna.reactscan.net/tx/0x175885d809ccfd99a572877bfbd5c7655e5732b7b2db4b9f008d9103190c1ea7) | — | no_trade | 6243 → 0 bps | LP_ABOVE_MAX, ECONOMIC_VETO |
| 407 | [`0x9ae12c…`](https://lasna.reactscan.net/tx/0x9ae12cbdbaf2eb0e24693d3ebe0b8dd3213c82999c9162ba0e52c704f8a29159) | [`0xc566ab…`](https://sepolia.basescan.org/tx/0xc566abded2c088f80a22ccb924324f0dcb5d7be43b4223c3d02951ab14687c20) | [`0x23570d…`](https://sepolia.basescan.org/tx/0x23570df89878712c6ab122898313945e0f781e96f085cd05ec04c29131ab9dbd) | [`0x06fe9d…`](https://lasna.reactscan.net/tx/0x06fe9dad7d68f052c070951870d20847545bd4d8e79f8e6977e5ba9f0da2dbdd) | — | no_trade | 5293 → 0 bps | LP_ABOVE_MAX, ECONOMIC_VETO |
| 408 | [`0x791ed7…`](https://lasna.reactscan.net/tx/0x791ed703b59b62924da36d51a9200c4bfa8a006f71f1552ca66e4f7e9df8f243) | [`0xf4649d…`](https://sepolia.basescan.org/tx/0xf4649d8d55e6ee7df8934aecc9b942d755ec4ef8ad62133907de14e83ed1cab6) | [`0xed84fc…`](https://sepolia.basescan.org/tx/0xed84fc91d241746521bd2fc8bc56eb349503fb9b7a1eeae06f18ce8dd05af97b) | [`0x979010…`](https://lasna.reactscan.net/tx/0x97901003d3dcc18957b911c5e06ccd111470a1a8c7df8fa677331f27af5670e8) | — | no_trade | 7582 → 0 bps | LP_ABOVE_MAX, ECONOMIC_VETO |
| 409 | [`0xe423ad…`](https://lasna.reactscan.net/tx/0xe423ad2d0aa146af7fd2109a58bfc4da57f50bef33bc9b73b404a48ba121ab32) | [`0x1e56f1…`](https://sepolia.basescan.org/tx/0x1e56f1ac5205f480b3b779bf3dc11d0130a5aeecc67137bd22c7b5074aea0f56) | [`0x04415f…`](https://sepolia.basescan.org/tx/0x04415face1e78845ed111b237eb4da2d7a6ce1d231086a5ece94bb7fe49cd7a7) | [`0xaff201…`](https://lasna.reactscan.net/tx/0xaff201e9907cac706f755695ef17deafbaf1354ed68adfc0ef5d5d33a89007db) | — | no_trade | 7654 → 0 bps | LP_ABOVE_MAX, ECONOMIC_VETO |
| 410 | [`0xad6958…`](https://lasna.reactscan.net/tx/0xad69588911980430c275245dacf87a922eef751d940606c974274895efa8ea6c) | [`0x0f29f4…`](https://sepolia.basescan.org/tx/0x0f29f4e3990079c7323dbee446fed785a94efc10376a4b1d560c08cf1fc52c7b) | [`0x43d70c…`](https://sepolia.basescan.org/tx/0x43d70c216174df33e1e4e68fc4a25d8d1a90e2ec1bef84f6040ec7dc26f2dd9e) | [`0xb694e2…`](https://lasna.reactscan.net/tx/0xb694e2ba68998df079be41474cf7489f4f62e494e38abc38374efca2e75b0122) | — | no_trade | 8352 → 0 bps | LP_ABOVE_MAX, ECONOMIC_VETO |
| 411 | [`0x223922…`](https://lasna.reactscan.net/tx/0x223922f7a7775ddc8a54bda65c0bb450b6352d8987684dd2a46345533d0f6069) | [`0x315a32…`](https://sepolia.basescan.org/tx/0x315a32918f5a177b8b16f761e33e98f1d24bef10b7636d7a9211c29c80e908e9) | [`0x241d24…`](https://sepolia.basescan.org/tx/0x241d246515545964b696b671b824394f5ab296fcb13872a191e6f74641b7eb88) | [`0x6ef83e…`](https://lasna.reactscan.net/tx/0x6ef83e4d056b91c1f5e33d6b6789180aa13a8a3d19adf01972f31db281574340) | — | no_trade | 8352 → 0 bps | LP_ABOVE_MAX, ECONOMIC_VETO |
| 412 | [`0xc81ecd…`](https://lasna.reactscan.net/tx/0xc81ecdff1b1217cd042ccd622fb9aed136719d5625bd47c77e7fb1899441c123) | [`0x2920ce…`](https://sepolia.basescan.org/tx/0x2920ce50f97bfd4a308c3a94f7fb425da058b01d8367c45c272d15018762693e) | [`0x44c2f6…`](https://sepolia.basescan.org/tx/0x44c2f6f1df53a1a0f5e6ce7a6ddc5c6a341e3cbb38de289e25b458dd8b3e292e) | [`0x21dd99…`](https://lasna.reactscan.net/tx/0x21dd996138b8c19b88a1a0e31413f9fbecdbe76e8a25f84b47b1df87c88341fe) | — | rebalanced | 9118 → 4000 bps | LP_ABOVE_MAX |
| 417 | [`0x25db56…`](https://lasna.reactscan.net/tx/0x25db56e45f25f53252563a3ee54a465261aef84c68e786da125695db7036123e) | [`0xe68158…`](https://sepolia.basescan.org/tx/0xe681581dda05b6d7028654b36b8f6127d6d0507848be5b8e3da19ca8f56ebdaa) | [`0x6c7171…`](https://sepolia.basescan.org/tx/0x6c7171cde3a289c63cd8c13f983eaf7f571d9859ea63512cdc89210118412bc0) | [`0x78120c…`](https://lasna.reactscan.net/tx/0x78120c7b9d20a675362144534e1493d4e54fa11ae1b2b6c0807fbd39d695c818) | — | no_trade | 6916 → 4000 bps | LP_ABOVE_MAX |
| 418 | [`0xc10f25…`](https://lasna.reactscan.net/tx/0xc10f25b1ee74eb7530e3c8319dcd348f1c3620851a708a06b9bcded43f852334) | [`0xd131d1…`](https://sepolia.basescan.org/tx/0xd131d188672e9ccc503134a142265a5aa430ec6f58410196eedb951e935951c6) | [`0xae8360…`](https://sepolia.basescan.org/tx/0xae83607ab3fcd05174d98a089cb1ed476228e1d53df695791f4315b7b43cafcb) | [`0xe0864c…`](https://lasna.reactscan.net/tx/0xe0864c626adbe730266f880229e74099b291ef9a59e790622bfae203fb3323da) | — | no_trade | 6958 → 4000 bps | LP_ABOVE_MAX |
| 419 | [`0x0f1ca3…`](https://lasna.reactscan.net/tx/0x0f1ca305a383a0238d09ecb47263db2ae630598b74e14048e7a6a2127fd6c2d1) | [`0x13d0ff…`](https://sepolia.basescan.org/tx/0x13d0ffd7e28de06ad667fb3d48cba717e9ec02ad625d6939c64b2b3c6b7bf0f0) | [`0x4250fc…`](https://sepolia.basescan.org/tx/0x4250fc506c78dfda335709a92afef41802e58797f980a337856f989a798c78b3) | [`0x598c28…`](https://lasna.reactscan.net/tx/0x598c28d60443c9a84f1215b891b598d8d51348c106f88794bdd0ccb050c257cd) | — | rebalanced | 6946 → 0 bps | LP_ABOVE_MAX, ECONOMIC_VETO |
| 420 | [`0xbb9745…`](https://lasna.reactscan.net/tx/0xbb9745b068119c95c6fe9fdc1d35fdf206c3fb92d3b736df64a0dd57e2648137) | [`0xf5738c…`](https://sepolia.basescan.org/tx/0xf5738c9cd2f1db9d88b0ff781b303f39134dc0d5bdeead32395f066bf23277e3) | [`0xb013ba…`](https://sepolia.basescan.org/tx/0xb013bac92dafa72715b6189e175f35d80291faba723e9c25e72a5521364e6ca2) | [`0xa19095…`](https://lasna.reactscan.net/tx/0xa19095d5dff828e7cffc666462655c42a3b9ee0c45714bb3936b61e5500cb5c7) | — | no_trade | 6959 → 0 bps | LP_ABOVE_MAX, ECONOMIC_VETO |
| 421 | [`0xb281fb…`](https://lasna.reactscan.net/tx/0xb281fbd5080fd9e522375c0d781c7c807ef922152c1ad81451768b18aaaaf6e6) | [`0x168716…`](https://sepolia.basescan.org/tx/0x16871655021a539c679a11fabc72ef0ef9b62c7312ffa7ac43d36e790c9db18a) | [`0x28b417…`](https://sepolia.basescan.org/tx/0x28b417bf2471b2f945c353488b18de1150bef488f65a2cef9e86385b93720ed8) | [`0xa27a42…`](https://lasna.reactscan.net/tx/0xa27a42604db293c12b1bb148aa2c351061f29a770d9142dcad13357bb1b9c108) | — | no_trade | 7365 → 0 bps | LP_ABOVE_MAX, ECONOMIC_VETO |
| 422 | [`0xe8a223…`](https://lasna.reactscan.net/tx/0xe8a223a3495cae0bad0b73bf80191be0f8713bd6d3a905261d8dd39cef814716) | [`0x25c94c…`](https://sepolia.basescan.org/tx/0x25c94ceb479ffefda04421aed1f557ed13de410b41d3c7e1e649ac33a042fde2) | [`0x16514a…`](https://sepolia.basescan.org/tx/0x16514a167e0d64259dcb017c56bf6c23b18395cd0476667ee77ebe745d2f5075) | [`0x2dfec1…`](https://lasna.reactscan.net/tx/0x2dfec19f83f925400b9aeaf571b5aad6c6714ba1701fa9dcdf7853901d446018) | — | no_trade | 3250 → 0 bps | ECONOMIC_VETO |
| 423 | [`0xf2f548…`](https://lasna.reactscan.net/tx/0xf2f5489feaa8b6f23636d075d6868ef4b161233f925311fbd416e2b572390354) | [`0x70c044…`](https://sepolia.basescan.org/tx/0x70c0447247f8e9164c26bed9bc68371f31cf2d51ff91970f610b942fbff9faac) | [`0x1dfb07…`](https://sepolia.basescan.org/tx/0x1dfb072cd306ef02089cc9893eb82d7a0b096384a7b250e3bc105b3b3734d753) | [`0xf24696…`](https://lasna.reactscan.net/tx/0xf24696dd380af723f6223d5225c11035b56e3146b301321d5534eec700edb8e4) | — | no_trade | 7561 → 0 bps | LP_ABOVE_MAX, ECONOMIC_VETO |
| 424 | [`0x0ef977…`](https://lasna.reactscan.net/tx/0x0ef977927b9125414ad3866b9ab3dd6231755ada43d95f7c652a096b600bb960) | [`0x7b7ed0…`](https://sepolia.basescan.org/tx/0x7b7ed01a84f41f53abe3295da806dbea37252be1b40f10369a1f13b1f4d73824) | [`0x6f1884…`](https://sepolia.basescan.org/tx/0x6f1884d6598fc1003fafb8c901e07d11021aa4468be16481cd0336792fa8bdd0) | [`0xea0f9c…`](https://lasna.reactscan.net/tx/0xea0f9c989ad54d437f703ac677ccbc5ffa5ed08c5d264906e39a3e0403c0002f) | — | no_trade | 8134 → 0 bps | LP_ABOVE_MAX, ECONOMIC_VETO |
| 425 | [`0x32ed8b…`](https://lasna.reactscan.net/tx/0x32ed8b221a0844b4fad39133dea5d294bda99c45ae074ed2f5937b236156419c) | [`0x3cd572…`](https://sepolia.basescan.org/tx/0x3cd572d5cb4080e9e53a108951467ec7c7ccf2f07889bca0061297788f0d8118) | [`0xb48c53…`](https://sepolia.basescan.org/tx/0xb48c53cf7439be94b07db27661b5775f4652ee6e1d5de3103d2bcf067e724646) | [`0xa46248…`](https://lasna.reactscan.net/tx/0xa46248d50dc9f412426e4e255850997df0bf0418eb6baf47f7d86f18b6678a63) | — | no_trade | 6641 → 0 bps | LP_ABOVE_MAX, ECONOMIC_VETO |
| 426 | [`0xb65c7b…`](https://lasna.reactscan.net/tx/0xb65c7b20f0885bd6b3a54e770e09780142c4288594e9939690bde6acd7e64491) | [`0x3a8023…`](https://sepolia.basescan.org/tx/0x3a8023f3656c076ef3df0fae3d2c6007aa68cddb4c60ab6bb4bd040f2b8a2361) | [`0x23f109…`](https://sepolia.basescan.org/tx/0x23f10942631a9fdb3a7a04b8c0709a7d01ab3e7bddb784d73e8e2bd578e29345) | [`0x14f1ee…`](https://lasna.reactscan.net/tx/0x14f1eeb7a8c61acb49eaecc642d1a50a04a19ae21b29f8b9bc35b548f492bcb2) | — | no_trade | 5050 → 0 bps | LP_ABOVE_MAX, ECONOMIC_VETO |
| 427 | [`0x3a7a6e…`](https://lasna.reactscan.net/tx/0x3a7a6ef59c8f1d37636f048ce2334b36ebc3a77240db5e10eb63ac67c7889a35) | [`0x42effe…`](https://sepolia.basescan.org/tx/0x42effe7748aaa2aeac5c93c7d02d271f4c2d90d5c8028bf8ef8db5b1663a61f1) | [`0xbbc5e8…`](https://sepolia.basescan.org/tx/0xbbc5e8a61360f840a17f6f71c198fd0403b0fb6f560e6e4103bd87d079b1a6a7) | [`0x064d04…`](https://lasna.reactscan.net/tx/0x064d046451745062300488fec63d50f37c17476b5f2a6504cd796733b4b0949a) | — | no_trade | 5807 → 0 bps | LP_ABOVE_MAX, ECONOMIC_VETO |
| 428 | [`0x27a627…`](https://lasna.reactscan.net/tx/0x27a627f056f225838b8f1c80b386a9be182480af83ac098eec091b8279a30a86) | [`0xcee6de…`](https://sepolia.basescan.org/tx/0xcee6dea2ae39372dd13bbec058d4e891526492bf600f66caf01ecb6d2783ab94) | [`0xdda61b…`](https://sepolia.basescan.org/tx/0xdda61bb1033c7fb968a659bc9666a3f84fc245fa8ebc000262fbde31b50d616d) | [`0x417178…`](https://lasna.reactscan.net/tx/0x417178e7861aa22e0894bf28dc05fbfd1c59cd86d9362e177756c7a63efce346) | — | no_trade | 3940 → 0 bps | ECONOMIC_VETO |
| 429 | [`0xcddbea…`](https://lasna.reactscan.net/tx/0xcddbea4333d86526812e0be434ccc26eb3ae0254227d751112f733e5f57ad2e3) | [`0x1bbfba…`](https://sepolia.basescan.org/tx/0x1bbfbad5b810a8d24e108784e49eff30a93d8dc0aaf541c7fccb249f2c4dcf0a) | [`0x759e0a…`](https://sepolia.basescan.org/tx/0x759e0ad3625eed838ea8bbb319607df28c2a78eebd947299a672fd36144626c9) | [`0xd6f27a…`](https://lasna.reactscan.net/tx/0xd6f27af00ecd6cf64d1a41141bfcb79628806ac9de50a5fa3cc0908c19d7ec88) | — | no_trade | 2556 → 0 bps | ECONOMIC_VETO |
| 430 | [`0x9887ac…`](https://lasna.reactscan.net/tx/0x9887acfe33512e70dfc1ab0427bdd24205dc4f695a2301aa14bc19c60391f9a2) | [`0x53029f…`](https://sepolia.basescan.org/tx/0x53029fa10a26bf734baf627fd2bb8c5c6e1df32dcab73c04f89a06040b4795ce) | [`0x875097…`](https://sepolia.basescan.org/tx/0x8750979046a580564e226f9a1a6d93f90e6f66c5b1db66af33f6ebea3c7df246) | [`0x4f95f5…`](https://lasna.reactscan.net/tx/0x4f95f5d4014976168dca171666935ea09be56108d068f9bcec35b13f7b748a1c) | — | no_trade | 6387 → 0 bps | LP_ABOVE_MAX, ECONOMIC_VETO |
| 431 | [`0x4ce30c…`](https://lasna.reactscan.net/tx/0x4ce30cf9ebc324ac2399460e18ed99e9d7095dafaf1ad08333bf5bda31466c60) | [`0x67d58a…`](https://sepolia.basescan.org/tx/0x67d58a9c8c0d60b229f4c9adfd61cf50ccce8261ad643ef0ed62c9370d36fc71) | [`0x594eb3…`](https://sepolia.basescan.org/tx/0x594eb35a5f2f3d24008e2a97b59da32581590064f8ce531f4a7cc34eabdf87c2) | [`0xe1eb08…`](https://lasna.reactscan.net/tx/0xe1eb08d5cac60676b7157b40a06bddcfb8f0cc4f317f85efcbc2f222096dc8c8) | — | no_trade | 8753 → 0 bps | LP_ABOVE_MAX, ECONOMIC_VETO |
| 432 | [`0x2ae9c9…`](https://lasna.reactscan.net/tx/0x2ae9c9813617b66adc44931b67867633a328479061d1933d58bb5f0371b62f61) | [`0x1d40de…`](https://sepolia.basescan.org/tx/0x1d40deeefe026f8c8301cb40f5a9b9dcdc4cb64195ebd1aac6b920f1a0b6abb3) | [`0x2a1658…`](https://sepolia.basescan.org/tx/0x2a16585bd80d8875751a5151366bb61c0364cd8bf8d6cfe30951192b523a62df) | [`0xa7853a…`](https://lasna.reactscan.net/tx/0xa7853ad757a7a530b71e024c82a8ac5b52bcd42a7a2838d4fd06835a28175802) | — | no_trade | 8577 → 0 bps | LP_ABOVE_MAX, ECONOMIC_VETO |
| 433 | [`0x81a03a…`](https://lasna.reactscan.net/tx/0x81a03a6ccd36089bee33572a745f27451d3fb71f82fa676fd61f4804220e5474) | [`0xf9233c…`](https://sepolia.basescan.org/tx/0xf9233c9502123c23916b45354c945817c55aa05fb8e187633846ab92c40b34c5) | [`0x02d73f…`](https://sepolia.basescan.org/tx/0x02d73f0d85003d50a81f3053acb2115bc3f2cfb2381e0e4130c07c0cbc77d283) | [`0xec577f…`](https://lasna.reactscan.net/tx/0xec577fd25e7637590e20ba05722b725f2b671272c25da79bf177eae49f6f8a16) | — | no_trade | 2754 → 0 bps | ECONOMIC_VETO |
| 434 | [`0x788c07…`](https://lasna.reactscan.net/tx/0x788c0791552eefdbe6c97eec9dc8c2d790017ca3e046b6345385e30009275f91) | [`0xa7202e…`](https://sepolia.basescan.org/tx/0xa7202e81ea3b7a9b803d7dafc3af2f91395f09f30111ef4f3935f766508c2cd0) | [`0x83ed46…`](https://sepolia.basescan.org/tx/0x83ed46cf3e70ca79524f574de4425bea10e67688aab2ec2bbc2f90b9cc6f4706) | [`0x2c171c…`](https://lasna.reactscan.net/tx/0x2c171cf5d017033073383891ef996b2dd377e553dc16edb6c68bac62db17f0b6) | — | no_trade | 2805 → 0 bps | ECONOMIC_VETO |
| 435 | [`0xba22da…`](https://lasna.reactscan.net/tx/0xba22dae5c79edff70f72d4644c153eab5a64bdc018bd33490a029f331909bc93) | [`0xac7605…`](https://sepolia.basescan.org/tx/0xac7605fb7c46097443a34d9c4a1ec86570a7248c084ec21142928225ca88dcbd) | [`0xa754a5…`](https://sepolia.basescan.org/tx/0xa754a5e0a8df0781a7fce52450b2d000a061e95c34de0194ca1ad45398035282) | [`0x58b1b7…`](https://lasna.reactscan.net/tx/0x58b1b7899961442d705bde45e2fb95b68d4fd505aca413561cd1a2088f5bd6db) | — | no_trade | 2914 → 0 bps | ECONOMIC_VETO |
| 436 | [`0x3d0d9a…`](https://lasna.reactscan.net/tx/0x3d0d9acbc3044ba2b72bfb0390c010fdabcc1131eaf7311bf32aec0082c6d807) | [`0x006134…`](https://sepolia.basescan.org/tx/0x00613436df67cbdf9832705b035f6ca37ce20f1ce23057a16d74f566851133f3) | [`0x1767da…`](https://sepolia.basescan.org/tx/0x1767daeee31b55c1f47991106079465e5332e7a7c9b98b49002ef324c5cf6d28) | [`0x4b16dc…`](https://lasna.reactscan.net/tx/0x4b16dc947af8190575b93eeaf9628ea3f50f316a0612d3d80cb4c21ae267474b) | — | no_trade | 2408 → 0 bps | ECONOMIC_VETO |
| 437 | [`0x1a469c…`](https://lasna.reactscan.net/tx/0x1a469cb65811a5b8a5ee86568bacb2a951f34bb1157ef0bc62f976a0c5174f67) | [`0x6eab1e…`](https://sepolia.basescan.org/tx/0x6eab1eed19888c58276edc2bf3a2df70fbe1029a955abd7e16a73e6a00fc94f3) | [`0xa4d321…`](https://sepolia.basescan.org/tx/0xa4d3217b5f350a86c6e58d8daf2bccec14a8054f16585bcc740b9f1b14007911) | [`0xa0b5c5…`](https://lasna.reactscan.net/tx/0xa0b5c5e17bef97d210510f8e896a828628b04a788cb4585ec742bd3e97033584) | — | no_trade | 2202 → 0 bps | ECONOMIC_VETO |
| 438 | [`0xd99f2c…`](https://lasna.reactscan.net/tx/0xd99f2cd1f16d833422123380ee263205de02ede028eea08dcad0ac0ed5ddcfff) | [`0x1feecb…`](https://sepolia.basescan.org/tx/0x1feecbe57ccc9deae8193efac383078f01ef039c4cf36f50bc9a87d195166c2f) | [`0x28f215…`](https://sepolia.basescan.org/tx/0x28f215de9caf900d0f2876ff0c8fbbddef90a25d6d652e9452def2e6f1ce21ab) | [`0xb68d64…`](https://lasna.reactscan.net/tx/0xb68d641570d027c7d41b763f0754348591f68f074938867b16c918044b3a348e) | — | no_trade | 1912 → 0 bps | ECONOMIC_VETO |
| 439 | [`0xbbedb5…`](https://lasna.reactscan.net/tx/0xbbedb57813ee6c95a1dd9bdc38e2f7c794332eddee6eab0e33110f025d13cdcd) | [`0x9b9ab5…`](https://sepolia.basescan.org/tx/0x9b9ab599fd7aed9d78556637e3364d8be39e1d318e0e6c52eface1760bb2e266) | [`0xb526a9…`](https://sepolia.basescan.org/tx/0xb526a9886fb6deec1293b54ae3cd0ac50f79bae104cd1161c6818f09ae65d499) | [`0x492aaf…`](https://lasna.reactscan.net/tx/0x492aaf892a1bb8ec4073b56cf9a943ea1fbe5b9fb47de380b57f72d65eb4aac7) | — | no_trade | 1375 → 0 bps | ECONOMIC_VETO |
| 440 | [`0x9edba8…`](https://lasna.reactscan.net/tx/0x9edba8033fdedc1f52ba6729dc91785d2f1d8aeef28e2ff452c6dbc4558ba5d3) | [`0x471d5e…`](https://sepolia.basescan.org/tx/0x471d5ef6cf4158e980b08d7d3c3ce0a4ccf89e7a9a9b9babb576e4b4b623706a) | [`0x8cae20…`](https://sepolia.basescan.org/tx/0x8cae205c2795201cda880d57eb8af37a040d2f62c57aad891c1efe9d5353da73) | [`0x3ced8b…`](https://lasna.reactscan.net/tx/0x3ced8b746a32e13f3c032d206b60e387fde1680e1260277023df417a8d6d3603) | — | no_trade | 1113 → 0 bps | ECONOMIC_VETO |
| 441 | [`0xe69301…`](https://lasna.reactscan.net/tx/0xe69301061de54917b598296f24c5b2400786e5130ccc04b942ba6e98c8e010bb) | [`0x757c36…`](https://sepolia.basescan.org/tx/0x757c36c19770dc9a18afe0d0c81d3b432765384d20d3430c28ff55d92ab2b99d) | [`0x857c08…`](https://sepolia.basescan.org/tx/0x857c085f661eb7e6b467c98005d564f05c914769d91c6ade8ee20d6420e9b792) | [`0xbfe53f…`](https://lasna.reactscan.net/tx/0xbfe53f42f8841d15ddf990128dafdd690eb89c0235285d4b0f3691af52c5caa1) | — | no_trade | 859 → 0 bps | ECONOMIC_VETO |
| 442 | [`0x7af7a8…`](https://lasna.reactscan.net/tx/0x7af7a893f5252dd4433893fd635b59a93c4622de116a2b539c59fe73860d49e5) | [`0xf14edf…`](https://sepolia.basescan.org/tx/0xf14edf88ad769b251b31e87cca8beee4e4833dea7e2ba51514f01426b095651a) | [`0x44f537…`](https://sepolia.basescan.org/tx/0x44f5374e601f7fc82c20e652d28df9d7c581da6d23c1c14cd1fb8c047487768c) | [`0x03cd15…`](https://lasna.reactscan.net/tx/0x03cd150ee6bfd6a0cd1c75459210f55ef6b2f1d8cd1939b8326f02b287fb6b4e) | — | no_trade | 1522 → 0 bps | ECONOMIC_VETO |
| 443 | [`0xed1cb2…`](https://lasna.reactscan.net/tx/0xed1cb2d08b885df319531df000272b7c585ee5e9289a7ca11bbc3082e6762a90) | [`0xc07ec4…`](https://sepolia.basescan.org/tx/0xc07ec48b958d60ff9d6ddb61aa61ecc712c78344a9c60f04771227c127d583e2) | [`0x25fcb9…`](https://sepolia.basescan.org/tx/0x25fcb9985622422b06895605aaee674f2a72b05ec50fbb6cad0976e7a7a0277d) | [`0x6d859b…`](https://lasna.reactscan.net/tx/0x6d859b3c196221c91e5b7287dc026e922e2c1404e059d5ef71daa9e69e30a95f) | — | no_trade | 1205 → 0 bps | ECONOMIC_VETO |
| 444 | [`0xbf0d88…`](https://lasna.reactscan.net/tx/0xbf0d88248b061ae8c2b163bcee55feef29b3e58f2a7d5171b06a586406207c0d) | [`0xe9113c…`](https://sepolia.basescan.org/tx/0xe9113ccdbdc591699b99286d8794e874a5d27cb4ab869f6cc7773c2d7b9f1657) | [`0x903d44…`](https://sepolia.basescan.org/tx/0x903d44f5f790246ecfbeaa1af7c7337ced0eeb958d150df20c959f5746c77edf) | [`0xdb670e…`](https://lasna.reactscan.net/tx/0xdb670eaa5802d6ed7373c566046ccb8d87cac05b0c90668bcb4b1e6a0dc2bdf5) | — | no_trade | 1286 → 0 bps | ECONOMIC_VETO |
| 445 | [`0xee2374…`](https://lasna.reactscan.net/tx/0xee23746a6a405823891b51d78bfda17b1e8cd67958cc821c57597df10439f5a8) | [`0x4ecb19…`](https://sepolia.basescan.org/tx/0x4ecb19c4b8cf95cde380cc1f844ffd5a866493c87d6f082558c09a8329ba025f) | [`0xfa869a…`](https://sepolia.basescan.org/tx/0xfa869a0bd6c3c362009ac70edeadf3329103d323ba8d46841c9da555ab906ce1) | [`0x63190b…`](https://lasna.reactscan.net/tx/0x63190bbef16af6be978656b703ebf2d85571e11036b1ab9c9ea6c64d76644bd8) | — | no_trade | 1571 → 0 bps | ECONOMIC_VETO |
| 446 | [`0xc8f055…`](https://lasna.reactscan.net/tx/0xc8f05578a4679ae758165d5ee6a72a24390c750079cbfc227c99186a27f4f76f) | [`0xd5bf1b…`](https://sepolia.basescan.org/tx/0xd5bf1bcd03f5592c79648795d84d160180006b99cff356f1d0bf5b3cb2fc1eac) | [`0xd7ea0c…`](https://sepolia.basescan.org/tx/0xd7ea0c49b35c066fb51160b831ba642cccee1742f3dcb64b0bd53c6b251b0448) | [`0x91e658…`](https://lasna.reactscan.net/tx/0x91e658d6ff6c2a8364eeab3d1012fbb7c8da04001d9a59a95a7a24a8cd777280) | — | no_trade | 1581 → 0 bps | ECONOMIC_VETO |
| 447 | [`0x7324a8…`](https://lasna.reactscan.net/tx/0x7324a86dca24f6d55d405d72842b415379f969702efb2ae50df4325418463b89) | [`0xf564e9…`](https://sepolia.basescan.org/tx/0xf564e96ba9262da3f45bc7c18686c9f3362af2946d5a837152a3bf3dab9fbd12) | [`0x433111…`](https://sepolia.basescan.org/tx/0x433111bb161a99605227a0d2a54ab60ad89cbfa9105dbfc9c8ef6a31356b8a5b) | [`0xd6c723…`](https://lasna.reactscan.net/tx/0xd6c723a5dbf24f511179bf0d3fcb8169c56223109bc8d267cb38f13a3f9d55fe) | — | no_trade | 8465 → 0 bps | LP_ABOVE_MAX, ECONOMIC_VETO |
| 448 | [`0xabe818…`](https://lasna.reactscan.net/tx/0xabe818ac23210bf39d24ef17595df1cc299c27027f24cd03afd72dc5e8f4d83e) | [`0xd204b6…`](https://sepolia.basescan.org/tx/0xd204b6fef7621126928103b2a44997f7872426326a5145e9903f29d40637d9b5) | [`0xd90d19…`](https://sepolia.basescan.org/tx/0xd90d19e5877e7d4e11c252928b4d6d6ffb229463655a62e8eae2f66ffeaa4328) | [`0x653e08…`](https://lasna.reactscan.net/tx/0x653e08b160258e6999deececc93c71c56b4b0b4ad1400cdb9089e00fa3634e16) | — | no_trade | 8406 → 0 bps | LP_ABOVE_MAX, ECONOMIC_VETO |
| 449 | [`0x3f0664…`](https://lasna.reactscan.net/tx/0x3f0664b8f1ce7c3af8cc73f060a04df87055fa94315b80a507c2a2343a05ab71) | [`0x851915…`](https://sepolia.basescan.org/tx/0x851915614c80a481bc93ca5c3ce8d17ef3e5576075231b46747620db3ae5b6cd) | [`0x373792…`](https://sepolia.basescan.org/tx/0x37379292a46429f3428404ed6bac287136329867854ee03043d71f847fc9c5d7) | [`0xb8732e…`](https://lasna.reactscan.net/tx/0xb8732ef0f65e08cc61e876e3974e020867920d7eb8d9e3dd860967fa59eb830e) | — | no_trade | 9303 → 0 bps | LP_ABOVE_MAX, ECONOMIC_VETO |
| 502 | [`0x5ee8a9…`](https://lasna.reactscan.net/tx/0x5ee8a9d020c924a697ca57e8f50e6483da54bd3165d0f03679ad2fbb4587061b) | [`0xb72143…`](https://sepolia.basescan.org/tx/0xb721439fb55e47e99c5fd1d674ecddd72b99351bfa413d5c6ef4e95ebb242f92) | [`0x465e09…`](https://sepolia.basescan.org/tx/0x465e0991042f90e5b8edd807437b7b18653f74f927b71703aeccc4d8f6fde08f) | [`0x8b9f78…`](https://lasna.reactscan.net/tx/0x8b9f78218af62e925d79c4d20b29b036fbcd82979a78d3e5e52880a600c4a795) | — | no_trade | 6459 → 0 bps | LP_ABOVE_MAX, ECONOMIC_VETO |
| 504 | [`0x8844b9…`](https://lasna.reactscan.net/tx/0x8844b9f0e6394fc97554616856aa6b38924a57ebc44faad0ba5ab9ec90ef96d2) | [`0x9f07e3…`](https://sepolia.basescan.org/tx/0x9f07e3041bfe6e9e81bfe4051dba2ac417f0be9e1ef61467787a87f84635d7e8) | [`0xe405d3…`](https://sepolia.basescan.org/tx/0xe405d348abbd3b16cc6132840c103be35b1480cf4409ed9ff55d1b8d12736e15) | [`0xf9482d…`](https://lasna.reactscan.net/tx/0xf9482d6ea659aed69609711f0a7aa6cda5104fee84a49c7beb4c589c465f0f76) | — | no_trade | 5006 → 0 bps | LP_ABOVE_MAX, ECONOMIC_VETO |
| 505 | [`0x345bd3…`](https://lasna.reactscan.net/tx/0x345bd34f5a8ce7aae4ad20e0601c44dc9c1ae8311d1526a597a3681b2b029f33) | [`0xc03076…`](https://sepolia.basescan.org/tx/0xc03076230f48641df8e55ba2773b462f19c03fb2561399b8a0d35ae5401daf15) | [`0x4f766c…`](https://sepolia.basescan.org/tx/0x4f766c965603f0f08162c6fca5874c0f724652ac6759eebf86056c724d0b9369) | [`0x0a9ffe…`](https://lasna.reactscan.net/tx/0x0a9ffed6cdf732f7973aaf60d43781c0b5f5cd1f7521b48053def9d1dc9075ce) | — | no_trade | 5303 → 0 bps | LP_ABOVE_MAX, ECONOMIC_VETO |
| 517 | [`0xaef7d3…`](https://lasna.reactscan.net/tx/0xaef7d36737b46b3af3ced558836783ed4bbd636a65f892786e0bdeb40c78c6ed) | [`0x9078f9…`](https://sepolia.basescan.org/tx/0x9078f94958d200495afd8eca01d19753cae56799ce0bc0eb54bd08cfd05e9006) | [`0xea995f…`](https://sepolia.basescan.org/tx/0xea995f155a10ddf10f2500cce82143ef29930bc7fa2eeee7c18e3a3e4c0f7df5) | [`0xdeffd2…`](https://lasna.reactscan.net/tx/0xdeffd260909a781f1f7bc6cdb4d0ff39cab66e6ffa9b0a24c7bdda3911b23a94) | — | no_trade | 3436 → 0 bps | ECONOMIC_VETO |
| 522 | [`0xbb3ef3…`](https://lasna.reactscan.net/tx/0xbb3ef3919f24a9aa5cfd85451516c8363ce1808e25cbd8e00e474177936efdcd) | [`0x9a0874…`](https://sepolia.basescan.org/tx/0x9a0874e3a9df8423c8d3927a28a98aa8812554ab4a05d5ab1b1c6246cb46c28d) | [`0xccd863…`](https://sepolia.basescan.org/tx/0xccd8637b810cd0e66bb18d0c6ebe00afe19bbfa6ea07e68a04e01ddb5e184b12) | [`0xb7f46b…`](https://lasna.reactscan.net/tx/0xb7f46b006f31435d534c4c650d5c30fffcc78c16e398d6d646871609a4cc4a52) | — | no_trade | 3708 → 0 bps | ECONOMIC_VETO |
| 528 | [`0xf8ab10…`](https://lasna.reactscan.net/tx/0xf8ab103ba1dcf3a0bdb75c91b697618f8aa43b35c20b20486b68021d84c84218) | [`0x0f8a55…`](https://sepolia.basescan.org/tx/0x0f8a556fc4c0f03df9a632145e92ea7c5a81fc913f5a9112a02109c37914f52b) | [`0xbf803c…`](https://sepolia.basescan.org/tx/0xbf803c80b26b3a446929fe00322164b933eefef8f095f76b94b4050f2c21bdd4) | [`0x1ad8a5…`](https://lasna.reactscan.net/tx/0x1ad8a58ba66954ec158666a2f4ee4cd8a0a541bc93c255d2a4b6948843b9ce40) | — | no_trade | 7925 → 0 bps | LP_ABOVE_MAX, ECONOMIC_VETO |
| 531 | [`0x5f9b9f…`](https://lasna.reactscan.net/tx/0x5f9b9f4113e4b186b79d5f7fb5f43a3ebbf2ab044d368936375aa694d8785143) | [`0x87b689…`](https://sepolia.basescan.org/tx/0x87b689eb3893ce93d0f70caca128f58c3f5795a63f91bf2f5cce32cb1494babd) | [`0xa652f7…`](https://sepolia.basescan.org/tx/0xa652f74ea835be344254efb9cd0fa69c1a0294772c9ebfac4d4cec3286188231) | [`0x3d50a8…`](https://lasna.reactscan.net/tx/0x3d50a8c3364e13b1041fe8aea7dff33331cf9a433c5730ffb61037dc03763a08) | — | no_trade | 3437 → 0 bps | ECONOMIC_VETO |
| 532 | [`0x6f66d9…`](https://lasna.reactscan.net/tx/0x6f66d951569ee879b1938ee1814cfa0899879076840847738db24c3c78f1bf4a) | [`0xa23cab…`](https://sepolia.basescan.org/tx/0xa23cab492ee09f5ed1dc500cda68f2be52aa5b09aaa42b0ad5fd0cc74b3115e5) | [`0xba7f9f…`](https://sepolia.basescan.org/tx/0xba7f9f96bb4a80c85ab553e00fd092a129a4217b82e4aa3db5a4839e295656ff) | [`0x38ed21…`](https://lasna.reactscan.net/tx/0x38ed218fbb6c1316a1d6ae2d319360683d0916901b3e0814880898206e946ed2) | — | no_trade | 3428 → 0 bps | ECONOMIC_VETO |
| 533 | [`0x514be5…`](https://lasna.reactscan.net/tx/0x514be5c2f5178a03da72317c219be824f9968e1a4ecf580863eaca1edfcea711) | [`0xd63eb0…`](https://sepolia.basescan.org/tx/0xd63eb004bdb1136405e5992bce95544dba7329215be9e8fb87a6d1acdaf40522) | [`0xcfb911…`](https://sepolia.basescan.org/tx/0xcfb911ee956f29f9c1b378249abc62acbf67510bad0523766132744fd9523822) | [`0xd5f55e…`](https://lasna.reactscan.net/tx/0xd5f55e985e8d36a258ef1a1d57aca6617e095f03b040786c02de8f8aa9d59300) | — | no_trade | 3429 → 0 bps | ECONOMIC_VETO |
| 534 | [`0x82b20b…`](https://lasna.reactscan.net/tx/0x82b20bb73705242bb50c6847cc1c4b0af6eb9458090d3808b321e9f7637a2d2b) | [`0x84b40a…`](https://sepolia.basescan.org/tx/0x84b40a384089712305d0d14904351a57032be06d75f5fcbc2bcf3f35de030277) | [`0xcb5122…`](https://sepolia.basescan.org/tx/0xcb5122fe57e252cae50aa38411f19deec93be5e0411ea7ab995fda67e2eaae7b) | [`0xf02a25…`](https://lasna.reactscan.net/tx/0xf02a25ccf3fe8d19fc2a0b9172e73ed7b19616b9ef083b2dc4421a15e7a74bb2) | — | no_trade | 3431 → 0 bps | ECONOMIC_VETO |
| 535 | [`0x011aa8…`](https://lasna.reactscan.net/tx/0x011aa84ed352e52ad8a5620168b8ea53d8a5f27458755a21f16793cedaa4fb05) | [`0x94df67…`](https://sepolia.basescan.org/tx/0x94df67671329d575addbe26cab51240e110c5b53cd4b3c1f0b5ef6429c905ba1) | [`0x9bba13…`](https://sepolia.basescan.org/tx/0x9bba13ea58f7f10452d4e1d8b31acc8cc36c7eff6597301a0f8ae31b323ea814) | [`0xaa4449…`](https://lasna.reactscan.net/tx/0xaa4449c4716d7db4661a9e16b05b4387e4b3665a24bdc16e263fac8e7c4b7fbe) | — | no_trade | 7667 → 0 bps | LP_ABOVE_MAX, ECONOMIC_VETO |
| 536 | [`0x3e9bad…`](https://lasna.reactscan.net/tx/0x3e9bad45ede459c2d263421fcb8659e4f3f7f856ee3f5e5e0056c77438976622) | [`0xd47703…`](https://sepolia.basescan.org/tx/0xd477035d4975199855b144feb4998d3b5d62b56b378957492b32566ec801e56a) | [`0xc3ca24…`](https://sepolia.basescan.org/tx/0xc3ca24696287fae593c66ee1fe847aa2b26249d7e725705915935d87a2ed2e3b) | [`0x5b8227…`](https://lasna.reactscan.net/tx/0x5b8227440ebda9aaa485f6a64b7b29dd1e9c0106a95b53f62fb6dd5a4e84c40b) | — | no_trade | 7737 → 0 bps | LP_ABOVE_MAX, ECONOMIC_VETO |
| 537 | [`0x4deed3…`](https://lasna.reactscan.net/tx/0x4deed360133de379c4a65a05844d1970ec44489503f58aa3912b09d295a06518) | [`0x69c556…`](https://sepolia.basescan.org/tx/0x69c556e57d578e63d07715cebbf96c5858e793b16268e9ca74444dcbb330b712) | [`0x0b9225…`](https://sepolia.basescan.org/tx/0x0b92256574defbc2abc4dc199f432f36e5fa24d2b1fdc48adcc0f45a9006b385) | [`0x8ee9a1…`](https://lasna.reactscan.net/tx/0x8ee9a1002ed5bd66e181f567f0564d865ab1a4e8a18769133c8b128ec34b1edb) | — | no_trade | 7930 → 0 bps | LP_ABOVE_MAX, ECONOMIC_VETO |
| 538 | [`0xe31e26…`](https://lasna.reactscan.net/tx/0xe31e26ae3532328a4f6ab1464d303201978fae7cb83e04506ba63384f40a1086) | [`0x375215…`](https://sepolia.basescan.org/tx/0x375215c9fa86a7c5d03597577e1cb17b9ad934fc71e0d4562bf47e2752571d26) | [`0x2515df…`](https://sepolia.basescan.org/tx/0x2515df3a2ac3fa93eb93f3417abc2990297f43ffa242701c3cda160ae5c47f90) | [`0x6a5ef9…`](https://lasna.reactscan.net/tx/0x6a5ef987c79500d87576dd5919e271334fe045c22d2ca6ffd3715d38cca8adce) | — | no_trade | 7468 → 0 bps | LP_ABOVE_MAX, ECONOMIC_VETO |
| 539 | [`0x2bd156…`](https://lasna.reactscan.net/tx/0x2bd156fb2a8688354aef56e8f1078eff155a60f70d49bd7d426b71d7ce84df3a) | [`0xd7f188…`](https://sepolia.basescan.org/tx/0xd7f188bc93f2b26d1104a9565ed30893a2b9ee83c470acd2147baab1a8a4b02f) | [`0xb91015…`](https://sepolia.basescan.org/tx/0xb9101555c31c87d1a21d309cb3e51879c4af4c852063578626ccccb51ef6442e) | [`0x3e069a…`](https://lasna.reactscan.net/tx/0x3e069a1e6de68376cb8e5ca23a69aae65dd3e0f74852809f80fd6cc553e3fd9a) | — | no_trade | 8396 → 0 bps | LP_ABOVE_MAX, ECONOMIC_VETO |
| 540 | [`0xdfd8d6…`](https://lasna.reactscan.net/tx/0xdfd8d6fc1298f6b0652d58e57b9c8ca235bacdc819c7689556b56999cb37f78f) | [`0x4affe4…`](https://sepolia.basescan.org/tx/0x4affe4c84e16d6a9de2c6e3a24f0dc3b48ecc60678dbb79262ea26acc1b62eb3) | [`0xf57232…`](https://sepolia.basescan.org/tx/0xf57232c1412f4fe5b5c06ba2e1f17adf0b54fdfb7c04b470967a2f1f43df017b) | [`0xb457b0…`](https://lasna.reactscan.net/tx/0xb457b0cf1f6dd122c2a67bd24dd353245faee861c4c86b8841684f0595db62c7) | — | no_trade | 6441 → 0 bps | LP_ABOVE_MAX, ECONOMIC_VETO |
| 541 | [`0xf92061…`](https://lasna.reactscan.net/tx/0xf92061466b1feeb0c7b0ec87e5c600b57ee2af31d0c12e514c6a9dd4207bf8d6) | [`0x1971ff…`](https://sepolia.basescan.org/tx/0x1971ff55d861383f3d261cbe95d4383648ffad6284c2f6d81239f4ef06ca75cd) | [`0x4359bb…`](https://sepolia.basescan.org/tx/0x4359bbb2d899dfa8a3a56f8e7cf2de67456449f0ad3d44da0055e5a75d8dafb3) | [`0x6c3955…`](https://lasna.reactscan.net/tx/0x6c3955d0688257e0c803ab9deca35d24aca1ae440a00c780651ac47dceb34fbc) | — | no_trade | 8443 → 0 bps | LP_ABOVE_MAX, ECONOMIC_VETO |
| 542 | [`0x7288b3…`](https://lasna.reactscan.net/tx/0x7288b3cd46dfc1b17fcebde0954a716a5252f92a7d349fd37982a59c2911cd4d) | [`0x66eaa7…`](https://sepolia.basescan.org/tx/0x66eaa7cbd2d207d1edaff46dd372bfcadedd3de4075210f1ce6d0f17dc601caa) | [`0x053df4…`](https://sepolia.basescan.org/tx/0x053df4d3791b9ee2defc2976468838164616f23ca90eb93761c3ad37e7863c4d) | [`0x69befc…`](https://lasna.reactscan.net/tx/0x69befc915d052d7aca3e75869de79538c89fc943e7509652aa66ce29cfe4df8b) | — | no_trade | 6571 → 0 bps | LP_ABOVE_MAX, ECONOMIC_VETO |
| 543 | [`0x57e4c5…`](https://lasna.reactscan.net/tx/0x57e4c5baf3d49c9b6587e27040b9d91cd8d1bf34b04d5c751728fc729e4d78d7) | [`0x1ef87c…`](https://sepolia.basescan.org/tx/0x1ef87cf9ac4bde02ea641462d801478356b7c32bc7ce5e1e7fe54704fdda7903) | [`0x272bb0…`](https://sepolia.basescan.org/tx/0x272bb0d3aac7612b3dbdeb5610d1c5959927eef1b099bc759d1b6bd70be3e4ab) | [`0x3420cd…`](https://lasna.reactscan.net/tx/0x3420cdb61e218964f7210548fe2320a76bd347202a16d2d333533f3759587044) | — | no_trade | 5879 → 0 bps | LP_ABOVE_MAX, ECONOMIC_VETO |
| 544 | [`0x10ef29…`](https://lasna.reactscan.net/tx/0x10ef29cda957d51d9522541639296520a5245e5622a43ae471b982a2a8e9ae44) | [`0xca8f68…`](https://sepolia.basescan.org/tx/0xca8f680415069aa9a3901a552046b6c52a698270af1ff11e6b3175719671b59d) | [`0x006def…`](https://sepolia.basescan.org/tx/0x006defd7ea175d6527b42458930dc9921cb1ad88b7f73e778fe1f48505aec9d9) | [`0xb831a4…`](https://lasna.reactscan.net/tx/0xb831a4d33ad7c50d1e86430fd947c5421ca1dcf8f64644b67acfabd48543347c) | — | no_trade | 6772 → 0 bps | LP_ABOVE_MAX, ECONOMIC_VETO |
| 545 | [`0xbfbccf…`](https://lasna.reactscan.net/tx/0xbfbccf84ca8e1d6be1c3a2365437cc18eb8c68073903452782d8d562c6811771) | [`0xac6526…`](https://sepolia.basescan.org/tx/0xac65261419b286cdca9fdd205d05bbe66d1b47d27a702a93fdc9b07e17e794d3) | [`0xa19f21…`](https://sepolia.basescan.org/tx/0xa19f210e21dcc66b740479c7341ae70dcafb779e67062bc26a8f248059f78c13) | [`0xef9ef4…`](https://lasna.reactscan.net/tx/0xef9ef4cb4bd56a3c6be2e3dd7820eec409c0384dbe722cf01df638bbe3288513) | — | no_trade | 9598 → 0 bps | LP_ABOVE_MAX, ECONOMIC_VETO |
| 546 | [`0x38d7b1…`](https://lasna.reactscan.net/tx/0x38d7b1327c683717086254187683e993b84e8fd53010cc82f02dd7bf25e44890) | [`0xdb5c1b…`](https://sepolia.basescan.org/tx/0xdb5c1bdb207bdd4be9895f3369f8ef76f4d0a058931987cef81d213d452831c0) | [`0x5c9c5c…`](https://sepolia.basescan.org/tx/0x5c9c5cae7cda6e152a873616a73783fc0803110003ab86c917c760e98255077d) | [`0xea6c99…`](https://lasna.reactscan.net/tx/0xea6c99e63a76df001e9dea6b9bcf32fde54a3fbfb94c31ed18cc2e3ea7a132e2) | — | no_trade | 9006 → 0 bps | LP_ABOVE_MAX, ECONOMIC_VETO |
| 547 | [`0xcb4e8e…`](https://lasna.reactscan.net/tx/0xcb4e8e3b0976f6d19cca0a61fcb731e2a0477d4013d348b90be08197b6dbab4e) | [`0x16c6c4…`](https://sepolia.basescan.org/tx/0x16c6c402358e6acb96b77673fcab45428c1495b7dce523f098b3a95920321eaa) | [`0x13dd87…`](https://sepolia.basescan.org/tx/0x13dd87dfc5f431e7a63ad68e38f285946ca3e988dd5c1ba5c5db43bd15bc39bc) | [`0x0469ea…`](https://lasna.reactscan.net/tx/0x0469eae200787fa23785ed5b3aa3b026b444f1bac71fa80899da56d64e22b187) | — | no_trade | 2869 → 0 bps | ECONOMIC_VETO |
| 548 | [`0x42b588…`](https://lasna.reactscan.net/tx/0x42b58807e3adf55250130c945766a95d2d5f09658d18204ca6242a82f2f4a3c7) | [`0x8788c9…`](https://sepolia.basescan.org/tx/0x8788c9043fff0d4c03d16f1b882e2c598d6a285f3d2a298080cfd89df27cc6e2) | [`0xb5362f…`](https://sepolia.basescan.org/tx/0xb5362ffa0b56e0df077cc85629143039ef93cae1b930506106f3977a44f4b0aa) | [`0xa90230…`](https://lasna.reactscan.net/tx/0xa902304a5a38191a731a86d6079311489575d19188e6977da44e0bb6e6c5f0d9) | — | no_trade | 1897 → 0 bps | ECONOMIC_VETO |
| 549 | [`0x28f35d…`](https://lasna.reactscan.net/tx/0x28f35d1d32b8ba13f433c463661f062da532d000e56d5770a6c8067d76a4866e) | [`0x204735…`](https://sepolia.basescan.org/tx/0x2047356ff66c8f22e48dc7226cf9fcef937947d1b2b9fc0c97ee4a60419f49dd) | [`0x02b505…`](https://sepolia.basescan.org/tx/0x02b50548fefae5fb35dffc02a0e46181f79e621da4c7705ee9d4da6810e8ecd2) | [`0xeb01b9…`](https://lasna.reactscan.net/tx/0xeb01b9efc0322a891a2b0c4fc048aed3fbda42ba3c1adccf5222c15dabaa3c8a) | — | no_trade | 4435 → 0 bps | LP_ABOVE_MAX, ECONOMIC_VETO |
| 550 | [`0x13c8a8…`](https://lasna.reactscan.net/tx/0x13c8a8dab290cf2ee73fc253f9fc0a57d0d9f2a8e4c1dc04f24d30f54554cbdb) | [`0xc66f5d…`](https://sepolia.basescan.org/tx/0xc66f5d07e0f7d5a1f307821a76acbf024d8c875322a7f70711f97ee0dcb1a7fa) | [`0x470d1b…`](https://sepolia.basescan.org/tx/0x470d1baa64fd62017a57bd3e69d7f8b79d041ee03397991424f9fd6bb21b2e8e) | [`0xc38bda…`](https://lasna.reactscan.net/tx/0xc38bda6d76140625f9698f2b411a06372ef53c94e2628557940e569bf23e97bf) | — | no_trade | 9231 → 0 bps | LP_ABOVE_MAX, ECONOMIC_VETO |
| 551 | [`0x90628a…`](https://lasna.reactscan.net/tx/0x90628a413846ae3bafb6defbde2763b1b4b6af628357ddb66af946f352af7676) | [`0x8811e0…`](https://sepolia.basescan.org/tx/0x8811e0a50ebaabd689470bbd263132ef3a2c16bdd36737ef81fbb685b86d90e0) | [`0x600a49…`](https://sepolia.basescan.org/tx/0x600a497743979fef9627c7e64494133172b79336315057fd174b25f9e5d28932) | [`0xaabe00…`](https://lasna.reactscan.net/tx/0xaabe00b25796a0ee6198b3387a3b1fc4dd1f64d041fb770e1848ee25d7e91338) | — | no_trade | 9188 → 0 bps | LP_ABOVE_MAX, ECONOMIC_VETO |
| 552 | [`0xa135b1…`](https://lasna.reactscan.net/tx/0xa135b14f7e1d345a0127f7d4c0c4262b429f8932cd610a2b33ae8999f626a079) | [`0xd6649d…`](https://sepolia.basescan.org/tx/0xd6649d0e56874a3444b0a6d6916a4d36408323f9cc7e0f22c50d1859aa8e1cd9) | [`0x9a91f3…`](https://sepolia.basescan.org/tx/0x9a91f30c6027835e04d78e5f2968d2e1d69c32e110502351c1fab3d67b1dd7d0) | [`0xbc6859…`](https://lasna.reactscan.net/tx/0xbc685982ddfe212f4a6f6d8c74940d282ecfecb54f5b9e455756b8f0b22ce1c0) | — | no_trade | 5070 → 0 bps | LP_ABOVE_MAX, ECONOMIC_VETO |
| 553 | [`0xc7959a…`](https://lasna.reactscan.net/tx/0xc7959aea107746f383cc610f0db3f08d1ef54da3e9207c70dd34bb6d3468b3d6) | [`0xc1a35b…`](https://sepolia.basescan.org/tx/0xc1a35bd7cad1e1a0cc0d7766179ca775638b4b3be3b93e6a3a4b12d080ec8b71) | [`0x426a3a…`](https://sepolia.basescan.org/tx/0x426a3a179b4d6511039a9d74929de8a226e012ba8f281d18ecb516fc6e5e9cce) | [`0x9acd94…`](https://lasna.reactscan.net/tx/0x9acd94ac3c451c1265f2b707188a3bd7a1236af2571fb453208c10a93b2a41b6) | — | no_trade | 5167 → 0 bps | LP_ABOVE_MAX, ECONOMIC_VETO |
| 554 | [`0x2ce824…`](https://lasna.reactscan.net/tx/0x2ce824413c779a94354a487bc2d42889106a77ec055cb3a4a6743eb4ab2cf32f) | [`0x23034e…`](https://sepolia.basescan.org/tx/0x23034ea577f979b09a7058db5c503833576bf859dad30ced90ca3ef6f51ca8fe) | [`0x875d6f…`](https://sepolia.basescan.org/tx/0x875d6f31f8ad54273706fc0f90f3ab4009d23147f03b92233d972015c8a1f77a) | [`0x492953…`](https://lasna.reactscan.net/tx/0x4929535956977ab62ca80f34ca1d11b4edeeb9e66f0266b8d591cc726550e087) | — | no_trade | 9087 → 0 bps | LP_ABOVE_MAX, ECONOMIC_VETO |
| 555 | [`0x4937d8…`](https://lasna.reactscan.net/tx/0x4937d8e03d4b1846910580981fead87338fe4ea4cbbfcd2030c4734bc98bfd38) | [`0xdbf9a1…`](https://sepolia.basescan.org/tx/0xdbf9a159e54adb1a547324b0f47ec15f983e2602a466ade09e95aecbb812be05) | [`0xb81a40…`](https://sepolia.basescan.org/tx/0xb81a40cd5a867f9827410b86e6c1b5f96ddbb25747438f02ab0cb50d33b66ca1) | [`0xe80e5c…`](https://lasna.reactscan.net/tx/0xe80e5ca625da94ea122739c3abef1b77eeb07b7b1f0f9a2038d55d4b5eef83b8) | — | no_trade | 4365 → 0 bps | LP_ABOVE_MAX, ECONOMIC_VETO |
| 556 | [`0xbe1ddd…`](https://lasna.reactscan.net/tx/0xbe1ddd0592f4fa159cd06a8a39547e96a74b414166f94547e8cd1b9cf2ecf532) | [`0xe918c3…`](https://sepolia.basescan.org/tx/0xe918c34b6d14f8cc7e372b7954e2aaf908a80a4729fd2b86a6108171d1163f30) | [`0x35f8b9…`](https://sepolia.basescan.org/tx/0x35f8b9a20e5d7d9cc2a62d3c6c385d576aa470efb9d02b3c59e8e3ccfc4db3db) | [`0xc7810a…`](https://lasna.reactscan.net/tx/0xc7810a662072d7887d6c57435e6070c90765e248b00f247746747249456895ff) | — | no_trade | 4339 → 0 bps | LP_ABOVE_MAX, ECONOMIC_VETO |
| 557 | [`0xe29339…`](https://lasna.reactscan.net/tx/0xe293393475106c3dc22336203d6c6c5c215319e97ce5e00434e7480d4ca27ef0) | [`0xd35017…`](https://sepolia.basescan.org/tx/0xd35017908f5ea78e64938d67d2c16962495077bd16fe54621a98742e97dce90b) | [`0xca1eee…`](https://sepolia.basescan.org/tx/0xca1eeef807342b5177a4fada21d511b193e830c4d5b12b4b38be93c7948df3da) | [`0xdf6241…`](https://lasna.reactscan.net/tx/0xdf6241a00b45e6c2c066e0f96697be8b0139d6ae46f5feaede1cc8fc0ced0cf9) | — | no_trade | 5164 → 0 bps | LP_ABOVE_MAX, ECONOMIC_VETO |
| 558 | [`0xeb9bf6…`](https://lasna.reactscan.net/tx/0xeb9bf606d62182b26165b052bace8005dff536c6f5d12c9f253e7889218a0bfd) | [`0x3c7635…`](https://sepolia.basescan.org/tx/0x3c7635973d118929eca5d4e2e34f92ecb225882818bd5ede663d5b42198bc2e0) | [`0xc50f6d…`](https://sepolia.basescan.org/tx/0xc50f6dc33b8f8962727e8d83249dab90130ce9693096cd3397059d8a298f600a) | [`0xed8cda…`](https://lasna.reactscan.net/tx/0xed8cda0bbd87905724b738b34d3c24ed050951c37948b5e64d4b418856b4bd19) | — | no_trade | 5172 → 0 bps | LP_ABOVE_MAX, ECONOMIC_VETO |
| 559 | [`0xb6fd7b…`](https://lasna.reactscan.net/tx/0xb6fd7bfe99ece44e201541e49d753f2c8a2bff5de3d2dca298308e809a3d9ae3) | [`0x8c110a…`](https://sepolia.basescan.org/tx/0x8c110a6b0298b22cd0b62b43e20feb742635c4fa52e3c351a30263151038ebf9) | [`0xb164db…`](https://sepolia.basescan.org/tx/0xb164dbdf5d19624b62596a51175eee3896be028566ce0089142a3a356d0e899a) | [`0x0cac6c…`](https://lasna.reactscan.net/tx/0x0cac6cb558a51429093ed6aec72672b25d37f7c37e2cf9810c57898555218dfd) | — | no_trade | 5276 → 0 bps | LP_ABOVE_MAX, ECONOMIC_VETO |
| 560 | [`0x1290ce…`](https://lasna.reactscan.net/tx/0x1290ce73a6b62607f881885a25741920dc8012fbde3f5e53702ab1ca20997d87) | [`0x1b9cd9…`](https://sepolia.basescan.org/tx/0x1b9cd97d639cb2c6751548c7d24f24a9fb63c76b48651e76b1ff2436bd0638fc) | [`0xea4d12…`](https://sepolia.basescan.org/tx/0xea4d12061d74aa36b1c7f07a041fbcec62a4aeab9e05b09239294d331531aa04) | [`0x7efa0c…`](https://lasna.reactscan.net/tx/0x7efa0c01a67ae8542a73dd3277038feeb63ad2bde5b1ca3b314a7c161c1c0fb8) | — | no_trade | 4652 → 0 bps | LP_ABOVE_MAX, ECONOMIC_VETO |
| 561 | [`0x438faa…`](https://lasna.reactscan.net/tx/0x438faa02ca0ac88593d0fcd99a03317103751b443a77daacd8ca9b3449039338) | [`0x73e1fb…`](https://sepolia.basescan.org/tx/0x73e1fb1e00880e93f7f613c85f21553fc8b9132632d900d21b17eab3c38713d2) | [`0x3fc560…`](https://sepolia.basescan.org/tx/0x3fc5604ba2049013cb8682d480978bf2db10dc3064ebaaefc9b896c8f13a31da) | [`0x301881…`](https://lasna.reactscan.net/tx/0x301881724e949d57d571f902646d1db67ee372b88e1e5ca6b7c06e9e1f419f72) | — | no_trade | 4440 → 0 bps | LP_ABOVE_MAX, ECONOMIC_VETO |
| 562 | [`0x96c5b7…`](https://lasna.reactscan.net/tx/0x96c5b72b5b76c9b5a6fe3bccb532b9245d71e9c684edc0da1f3ccb9e2dd30c4c) | [`0xc0ddac…`](https://sepolia.basescan.org/tx/0xc0ddac9f7dd8c7c22bc6aaba2d9bde2ae393f3f45ae2576e05d345b803fe58ce) | [`0x498dcf…`](https://sepolia.basescan.org/tx/0x498dcf582b7bc432511a9e4836ce60cdbe25829bf37d645304c3751ba7802355) | [`0x940974…`](https://lasna.reactscan.net/tx/0x940974a6f33ac39a7c439389a9e3a49abb113d4396495e192816ea83f4f83ef0) | — | no_trade | 5019 → 0 bps | LP_ABOVE_MAX, ECONOMIC_VETO |
| 563 | [`0xc67630…`](https://lasna.reactscan.net/tx/0xc676305967a2986bebc60e6adfb85cf40ac11dbe36aff1f6dbf07baf96cf327e) | [`0x26abae…`](https://sepolia.basescan.org/tx/0x26abaee0df1402b11e8fd739a61da6a50d782d7287576851cbab22c5d74660dd) | [`0xeab72b…`](https://sepolia.basescan.org/tx/0xeab72bd4396775e0176b88d71c3652b867869d6960e7e98db87f3d6d084b6b58) | [`0x5949e8…`](https://lasna.reactscan.net/tx/0x5949e868718a7aa96261344c7cfa0ab6cf0205e7440999b291e24eeff53678eb) | — | no_trade | 7476 → 0 bps | LP_ABOVE_MAX, ECONOMIC_VETO |
| 564 | [`0xff26e0…`](https://lasna.reactscan.net/tx/0xff26e03449556a1082cdd60985a70ef0a74cee77a69da928edd5571a4d503986) | [`0x98dd49…`](https://sepolia.basescan.org/tx/0x98dd493e088a04d97ca4928a581ef69ae3f665092692558bfe571d43864e0513) | [`0x8a5e93…`](https://sepolia.basescan.org/tx/0x8a5e9331715eef3442704d776655f43d0a20e2beef68a05f2b027534fae9d0e0) | [`0x5cea74…`](https://lasna.reactscan.net/tx/0x5cea74090e0d522c2b5eff42de917398a0125b1d0f3e57ac7e30bf8113d97308) | — | no_trade | 5051 → 0 bps | LP_ABOVE_MAX, ECONOMIC_VETO |
| 565 | [`0xa11317…`](https://lasna.reactscan.net/tx/0xa1131747afa7bb141e71e2b6a6c282e5a0d35a788849c26746fe4737901aa9d6) | [`0x97e621…`](https://sepolia.basescan.org/tx/0x97e6215a3c9de563d84af6cba41536d0a237677a790cfff0b69faabfd5485b04) | [`0xad0fa6…`](https://sepolia.basescan.org/tx/0xad0fa6e9ac9f6c292e8abca91b8496e87e1ff72851de4212d72d116a272a7f89) | [`0xf37626…`](https://lasna.reactscan.net/tx/0xf37626e0a67c79fea6494059b50a230e84a19713881196081d0e2a3fbabfbb71) | — | no_trade | 7248 → 0 bps | LP_ABOVE_MAX, ECONOMIC_VETO |
| 566 | [`0xd952ea…`](https://lasna.reactscan.net/tx/0xd952ea0abac65caa72d0cae9851b1cd05c1d0cc0f7cde09dc418fd6ea89a02d7) | [`0x692faa…`](https://sepolia.basescan.org/tx/0x692faa0b6fd45a54f53feed9f22506791782490b4aa3aea21a7d927049d06b01) | [`0x4bd5d4…`](https://sepolia.basescan.org/tx/0x4bd5d4c443982cdc994304e0c39fbab7205dbcb1bd212290dd717a89d511b667) | [`0xa37236…`](https://lasna.reactscan.net/tx/0xa37236ba51f4e9148ae91e33628fface1776250df7259b4b20d97b13421a1787) | — | no_trade | 5383 → 0 bps | LP_ABOVE_MAX, ECONOMIC_VETO |
| 567 | [`0xa9358c…`](https://lasna.reactscan.net/tx/0xa9358c83e58dd600211ae11ff5252342ca174fe5140d173712b14c120939cc17) | [`0xf9b27a…`](https://sepolia.basescan.org/tx/0xf9b27a71a55f82e5d7cfd2561ffdacbfb9d23e4fea747394f55db8e0e9bd5b75) | [`0x8e4a32…`](https://sepolia.basescan.org/tx/0x8e4a3287b41b421d0a4bb597f8db2dc8e695951151fe2f489716103f842db2d7) | [`0xa5084a…`](https://lasna.reactscan.net/tx/0xa5084a3b2cd983988f3fca83153814d37cc9f3cf50beb86a6db6f6ff52d2da0e) | — | no_trade | 7263 → 0 bps | LP_ABOVE_MAX, ECONOMIC_VETO |

## Every cycle, including the ones that did not complete

| Cycle | Outcome | Opened | Asked | Posted | Judged | Result tx |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | no_trade | [`0xbdf660…`](https://lasna.reactscan.net/tx/0xbdf6605e875d0479c4a80d9606aaf0d5353de8ca68b386065ef8e9ac13da9cb6) | [`0x9061bd…`](https://sepolia.basescan.org/tx/0x9061bd5ab5bcaff8b4dd7cb69d8abf6ace5541af60dd1ad6584510889f942af6) | [`0x5dd032…`](https://sepolia.basescan.org/tx/0x5dd032c55a7a8481987a5818a7ea5c6a152bd8d5773c97f9ab026099ee74e59e) | [`0x2e3d77…`](https://lasna.reactscan.net/tx/0x2e3d770c64dbbf17a904dae5518f25a6a16c4c22de9adda12683219c97fd606c) | [`0x2e3d77…`](https://lasna.reactscan.net/tx/0x2e3d770c64dbbf17a904dae5518f25a6a16c4c22de9adda12683219c97fd606c) |
| 2 | no_trade | [`0xc97072…`](https://lasna.reactscan.net/tx/0xc97072c1be8d5caa9f660a9d1a2cad314b9525eec0b844431004d9bdf76b6245) | [`0x6c78b6…`](https://sepolia.basescan.org/tx/0x6c78b6f091be3041422e1f26f5925e8dee81e49f2de5f93d763ba30276813a09) | [`0x000f14…`](https://sepolia.basescan.org/tx/0x000f14ceae9da46da5bedba2b4db888605945954623b3175d77a91ed3b8b7adc) | [`0x230081…`](https://lasna.reactscan.net/tx/0x23008106daa683867979e9ed09d88aeab04f842a5da108b61393a197fa8a0b7c) | [`0x230081…`](https://lasna.reactscan.net/tx/0x23008106daa683867979e9ed09d88aeab04f842a5da108b61393a197fa8a0b7c) |
| 3 | no_trade | [`0x06b395…`](https://lasna.reactscan.net/tx/0x06b395fc07ee1b0572dbb9ca3f11e36dea156f7d4c3f4cc4248d8b97e2d83596) | [`0x1263bb…`](https://sepolia.basescan.org/tx/0x1263bbb9f70c777232f285d44afae775db4d6c93b729a308b6c9e40b657a39f0) | [`0xc39575…`](https://sepolia.basescan.org/tx/0xc395756968d3a84118c3af1b53288cafcdaaeaec3e4d1751c83bd8e06ca13c89) | [`0x7f6c59…`](https://lasna.reactscan.net/tx/0x7f6c59bd49a72543e637410095d9468364a55043721de0f141b4d341c369bcf0) | [`0x7f6c59…`](https://lasna.reactscan.net/tx/0x7f6c59bd49a72543e637410095d9468364a55043721de0f141b4d341c369bcf0) |
| 4 | no_trade | [`0xac0501…`](https://lasna.reactscan.net/tx/0xac0501a61defdcc8741cb864ba50381f41e4fb02631297d6f7a814030c6b3bd7) | [`0x8e5362…`](https://sepolia.basescan.org/tx/0x8e5362957f8ecd7e2d14fbdbf5e4a7e0c82d5a92dac3a77cefed492ae13c7c6e) | [`0xfc7a7b…`](https://sepolia.basescan.org/tx/0xfc7a7bc8637ef0ad056334a1eb042874cf21c8907dc1b8c3a185a45aa6d2fa8a) | [`0x1ddfc0…`](https://lasna.reactscan.net/tx/0x1ddfc00c6e7e4abefad5ef7b392d85f4a9c30c2d116421db81fe61014f46bc58) | [`0x1ddfc0…`](https://lasna.reactscan.net/tx/0x1ddfc00c6e7e4abefad5ef7b392d85f4a9c30c2d116421db81fe61014f46bc58) |
| 5 | no_trade | [`0x274c0b…`](https://lasna.reactscan.net/tx/0x274c0bc44b8fd358dddbd42a3f01252c319747cc2abf312a479817927de6c2cb) | [`0x8550dd…`](https://sepolia.basescan.org/tx/0x8550dd846e5a76368b9af9dba967decda53e9632a7087a5dc329ad3a85ededa7) | [`0xf0f555…`](https://sepolia.basescan.org/tx/0xf0f5557654caeed24ae82a459f53dfc86fc27c609d455975ba2c80e6d4eb22bb) | [`0x359103…`](https://lasna.reactscan.net/tx/0x359103353683ad74d3c7047324bd358f54b46ea14a0456311b5b4ede2fa8d491) | [`0x359103…`](https://lasna.reactscan.net/tx/0x359103353683ad74d3c7047324bd358f54b46ea14a0456311b5b4ede2fa8d491) · [`0xfd2343…`](https://lasna.reactscan.net/tx/0xfd23438fdd75877a31cfb49007413aea0a6852367b5a21b5827f53640d50b711) |
| 6 | no_trade | [`0xe946cf…`](https://lasna.reactscan.net/tx/0xe946cf6b8e777badb7f1516b06e5d73ff3e4a24a42512438393b6d1b22d0416e) | [`0xc88e13…`](https://sepolia.basescan.org/tx/0xc88e13b2657dcc16d45867a0b856a7faebb35e234bb054b553ae5dfaf3409655) | [`0xea0988…`](https://sepolia.basescan.org/tx/0xea0988a223cc0c7323b0f77b20081a27aa68d9457c75b5bc2e497333f3ec8f61) | [`0x21162d…`](https://lasna.reactscan.net/tx/0x21162d335770ebf0704a018a36ed398812914e370e2d8a6958f6a5c9d8f41e38) | [`0x21162d…`](https://lasna.reactscan.net/tx/0x21162d335770ebf0704a018a36ed398812914e370e2d8a6958f6a5c9d8f41e38) |
| 7 | rebalanced | [`0xf8548d…`](https://lasna.reactscan.net/tx/0xf8548d12fa49e91c15056bac9ddf7d582eeab736246379e4fca2f02ee7376f68) | [`0x0fc56e…`](https://sepolia.basescan.org/tx/0x0fc56e632164a1d7941c179e3d33d4ed16e07037a29cee4b0aebb60b62d4481c) | [`0xd86e97…`](https://sepolia.basescan.org/tx/0xd86e97d01c716e33d2f193779cc7e2324f659f3fae81f40448aba21a0e5a468c) | [`0x0ed24a…`](https://lasna.reactscan.net/tx/0x0ed24a17a6f20cecf751913755d6aa5b9f0cb0a37c3fb66c3c86f7aaa625cd5f) | [`0xca0880…`](https://sepolia.basescan.org/tx/0xca0880155d019e507a8839536fa67535c0541db91cfab603b71a787a3b46d0ff) |
| 8 | autonomous_exit | — | — | — | — | [`0x8256bc…`](https://sepolia.basescan.org/tx/0x8256bc064ca65f6adc98dcdae544e18b611772cba42ec72cac8de81f1f9d24e9) · [`0x4111d6…`](https://lasna.reactscan.net/tx/0x4111d6ae5548e17a4198c4df4a4f339f8c46053d1cfd53f799f36a22df3b4385) |
| 9 | no_trade | [`0x8413ac…`](https://lasna.reactscan.net/tx/0x8413accf82865e8e3608cb19b500df475bec737a54dd3b4ba5714f5d644f4919) | [`0xece54a…`](https://sepolia.basescan.org/tx/0xece54a0dceeea28587ef5c8640d2753372f13800c0ae428587ba2bc73ee7f319) | [`0x1b1431…`](https://sepolia.basescan.org/tx/0x1b1431b82e165722b973045359df77e7248c349361b7f0820ae3a9fccd633054) | [`0x8464f9…`](https://lasna.reactscan.net/tx/0x8464f98c167aea4d7ef2d18a58512f42b9c3bb5a261da9ed0cc3c94916b7cd59) | [`0x8464f9…`](https://lasna.reactscan.net/tx/0x8464f98c167aea4d7ef2d18a58512f42b9c3bb5a261da9ed0cc3c94916b7cd59) |
| 10 | no_trade | [`0xc1e5dd…`](https://lasna.reactscan.net/tx/0xc1e5dd4c986a60a58aa8370f9ed7f7797550b21189b06278e959fb59c39df07b) | [`0x7c1c75…`](https://sepolia.basescan.org/tx/0x7c1c7562c5c82de975efe25563b2d43cc3b33aca1da905bd3b7b0ba97fb1adc5) | [`0xd22c31…`](https://sepolia.basescan.org/tx/0xd22c3195673fe817b9d8e5a6657a24ecd07713a7fd5c32d501350c3039f29295) | [`0x829a77…`](https://lasna.reactscan.net/tx/0x829a77b7c0c9c49143922d39df1fa39d9437325ff638ba797a4a7549fd9459ae) | [`0x829a77…`](https://lasna.reactscan.net/tx/0x829a77b7c0c9c49143922d39df1fa39d9437325ff638ba797a4a7549fd9459ae) |
| 11 | no_trade | [`0x015176…`](https://lasna.reactscan.net/tx/0x015176301b7234adf417f5d312c53731a3d2532a90b2ff36b5793b9d042deb03) | [`0x53968e…`](https://sepolia.basescan.org/tx/0x53968ef9afbd9f1a31732cb3f24b3666935e5fe12537aead3d1e7c3248951fed) | [`0x62175b…`](https://sepolia.basescan.org/tx/0x62175bb5f3d70ca4819dfb6a3f318888b3a6d670b0f21ea29835af24acce53bc) | [`0x538a7e…`](https://lasna.reactscan.net/tx/0x538a7ed2836621ba0bd7e51cfb39a41a7b48aa90bc7a9efa3ae60086dea4491f) | [`0x538a7e…`](https://lasna.reactscan.net/tx/0x538a7ed2836621ba0bd7e51cfb39a41a7b48aa90bc7a9efa3ae60086dea4491f) |
| 12 | no_trade | [`0xb2d090…`](https://lasna.reactscan.net/tx/0xb2d090b7bbcbc5987732e416ae9d75379789ae03da0bae52e4dff644fb85217b) | [`0x81858b…`](https://sepolia.basescan.org/tx/0x81858b1dfe68cc8e1de2ed4168af7c7bbc4671a4a90ab05f449fc3559f82afd8) | [`0xc4cc53…`](https://sepolia.basescan.org/tx/0xc4cc53f1b2c05b8bbb9dc7194ab2f2f08e89fb5c53a44b494fc19aaf7b88d4ca) | [`0x56620d…`](https://lasna.reactscan.net/tx/0x56620d8339d66f0506fbe8da94f33ee1481e6455e13d6b24ed40b046220a2458) | [`0x56620d…`](https://lasna.reactscan.net/tx/0x56620d8339d66f0506fbe8da94f33ee1481e6455e13d6b24ed40b046220a2458) |
| 13 | no_trade | [`0x8b5a03…`](https://lasna.reactscan.net/tx/0x8b5a03e090bd7bec7335f0a9f5061c26c37a9f3b6a13262cb96dcfcc6e29646a) | [`0x590e57…`](https://sepolia.basescan.org/tx/0x590e5795e92405663e6f1bcf74bf20e3399944a6290cb2cf6c5b7e37cf83537f) | [`0x85413d…`](https://sepolia.basescan.org/tx/0x85413d62685bef94967b61ec3c9a404abf6a66468a7257da9f53012cb7a3046b) | [`0xa100d0…`](https://lasna.reactscan.net/tx/0xa100d033428a31e26efcc60d3dcc03e0dc4a0ac5ec522daf91037de742bec64b) | [`0xa100d0…`](https://lasna.reactscan.net/tx/0xa100d033428a31e26efcc60d3dcc03e0dc4a0ac5ec522daf91037de742bec64b) |
| 14 | no_trade | [`0x8d2efb…`](https://lasna.reactscan.net/tx/0x8d2efb8dfe4c0471e7ea4f3b46d766b75a8f274fbdbe871efc543cb5e62bd722) | [`0x2d8bf0…`](https://sepolia.basescan.org/tx/0x2d8bf001360ec115fb6baafdb2a3ccf9c40b823b8817f40b38e08fe91faa2e0e) | [`0x46019d…`](https://sepolia.basescan.org/tx/0x46019d940abc19427ce719b8f69c6b085b670ceb6248ecac965031b204d63184) | [`0x3539da…`](https://lasna.reactscan.net/tx/0x3539da20b7d9d088d3731df942575a4b4d331d34d1cd4b233664f7f120574c4c) | [`0x3539da…`](https://lasna.reactscan.net/tx/0x3539da20b7d9d088d3731df942575a4b4d331d34d1cd4b233664f7f120574c4c) |
| 15 | no_trade | [`0x82df54…`](https://lasna.reactscan.net/tx/0x82df5497ee737443c8cc58ccbfdd253cbff72d98203d11613807133d6fabe7ae) | [`0x19e520…`](https://sepolia.basescan.org/tx/0x19e5203ffc288505eeb7e0c10248ecc90da167a77c47cdee7520dbff37739968) | [`0xe67a8d…`](https://sepolia.basescan.org/tx/0xe67a8dcd053827db6f56f18f7dcd233e5e2af144902313d3199d4b908e9ce162) | [`0xb79e5b…`](https://lasna.reactscan.net/tx/0xb79e5be5a493b2488c6d344396e64a21ed4cd7a2dd3a655bddfac6e400999b79) | [`0xb79e5b…`](https://lasna.reactscan.net/tx/0xb79e5be5a493b2488c6d344396e64a21ed4cd7a2dd3a655bddfac6e400999b79) |
| 16 | no_trade | [`0x5bb484…`](https://lasna.reactscan.net/tx/0x5bb484ebf796c282821665f47fd1149bb8df1692058aec1a4ec00be327256c39) | [`0x68dc05…`](https://sepolia.basescan.org/tx/0x68dc059091b9a24eb6b02ef3fa3cff2864988f86583af631fb478c547341b232) | [`0x0ad7e6…`](https://sepolia.basescan.org/tx/0x0ad7e657cfd0f907b2b0e82cf7effbc4a15e5c1a67bad4cb3cfddf301b16c87b) | [`0x652326…`](https://lasna.reactscan.net/tx/0x6523269ed111b8379817de5d44b2a32432f31f160b27753474a120d751d39473) | [`0x652326…`](https://lasna.reactscan.net/tx/0x6523269ed111b8379817de5d44b2a32432f31f160b27753474a120d751d39473) |
| 17 | no_trade | [`0xba4377…`](https://lasna.reactscan.net/tx/0xba43772638237f2c857528a1a8f44b4cffbe9bffb478a537c61a61b076024623) | [`0x7c3a33…`](https://sepolia.basescan.org/tx/0x7c3a33b437a7b110054c2faad91e94ea99709bc1362e3fb57997d623c86539b6) | [`0x81c0a0…`](https://sepolia.basescan.org/tx/0x81c0a06a1ebcd28114d4f70e3a91c45845f4e095571665fc85246cb437817e7a) | [`0x771508…`](https://lasna.reactscan.net/tx/0x77150860fa7073f5f4418ec45698f47428a6ea14f2f6ff41d91af0fb658c1c7c) | [`0x771508…`](https://lasna.reactscan.net/tx/0x77150860fa7073f5f4418ec45698f47428a6ea14f2f6ff41d91af0fb658c1c7c) |
| 18 | expired | [`0x270a5f…`](https://lasna.reactscan.net/tx/0x270a5fa4d4db657f1989b3a25485221e0f4eb381d6622fc98f746cad7737d660) | [`0x3a23b0…`](https://sepolia.basescan.org/tx/0x3a23b063841dc5bb31bf971417e08afdd52e8314ba2d8afcb89d9640de2df208) | — | — | [`0x5a069e…`](https://lasna.reactscan.net/tx/0x5a069e41e0d3c1f8aa3b89650722f3ae5aa2a12c7e248f54a2ef277b0575ae92) |
| 19 | rejected | [`0x5a069e…`](https://lasna.reactscan.net/tx/0x5a069e41e0d3c1f8aa3b89650722f3ae5aa2a12c7e248f54a2ef277b0575ae92) | [`0xf8758d…`](https://sepolia.basescan.org/tx/0xf8758d205688937572ab6bd43c4dd24c3339eedd33edc3ec2217719506a60418) | [`0xf8e553…`](https://sepolia.basescan.org/tx/0xf8e553a1aa61add191c00b27b69360fe9b63d23223d2b320b56cf507ad51d6e7) | [`0x742e4e…`](https://lasna.reactscan.net/tx/0x742e4e01c922d498e4a8cc9a774583f4a9a5cb5b5b86c4444e273f8db9033fe2) | [`0x742e4e…`](https://lasna.reactscan.net/tx/0x742e4e01c922d498e4a8cc9a774583f4a9a5cb5b5b86c4444e273f8db9033fe2) · [`0xcabf62…`](https://lasna.reactscan.net/tx/0xcabf6248d2920ddad8e102d877ad681b1138a38615018d06d023311f11b3ed4f) |
| 20 | expired | [`0xcabf62…`](https://lasna.reactscan.net/tx/0xcabf6248d2920ddad8e102d877ad681b1138a38615018d06d023311f11b3ed4f) | [`0x47759b…`](https://sepolia.basescan.org/tx/0x47759bc3fa3cfd7e9032ab6432e832bcb99a83528499e1b72f56f7710ec92ac4) | — | — | [`0x66d045…`](https://lasna.reactscan.net/tx/0x66d045fd645f0fdd4341e0fbb3bcbb311b583435f1599dc25a2b7ff37b5b9d1b) |
| 21 | expired | [`0x66d045…`](https://lasna.reactscan.net/tx/0x66d045fd645f0fdd4341e0fbb3bcbb311b583435f1599dc25a2b7ff37b5b9d1b) | [`0x4b98bb…`](https://sepolia.basescan.org/tx/0x4b98bbcce61becc3e41c3bdcee0d4a795ab5994d893d00cbbb86fd501bee0e97) | — | — | [`0x1a6a13…`](https://lasna.reactscan.net/tx/0x1a6a13cf3978664de721c40500f6c799755ed8a136fc2f9fceb9505fb3246964) |
| 22 | expired | [`0x1a6a13…`](https://lasna.reactscan.net/tx/0x1a6a13cf3978664de721c40500f6c799755ed8a136fc2f9fceb9505fb3246964) | [`0x558065…`](https://sepolia.basescan.org/tx/0x5580658f612282ad056aa6d27d536e2c3e4df9631198fc9c2ad0de2857aa924c) | — | — | [`0x27fe26…`](https://lasna.reactscan.net/tx/0x27fe263f0d3d39981a2b5cac32bf02ed5bb326899bca984d5a4a0ba6135ae535) |
| 23 | expired | [`0x27fe26…`](https://lasna.reactscan.net/tx/0x27fe263f0d3d39981a2b5cac32bf02ed5bb326899bca984d5a4a0ba6135ae535) | [`0x6def1c…`](https://sepolia.basescan.org/tx/0x6def1cb7720b7040781e0a0443cb5e1c6ab9356b12bf4625a1b4784233f5b59d) | — | — | [`0x1af76b…`](https://lasna.reactscan.net/tx/0x1af76b5366cb6bf95753cba56872669cc2b741f2453068bfe4635c2d2748740c) |
| 24 | expired | [`0x1af76b…`](https://lasna.reactscan.net/tx/0x1af76b5366cb6bf95753cba56872669cc2b741f2453068bfe4635c2d2748740c) | [`0xc81525…`](https://sepolia.basescan.org/tx/0xc815258fbce0e16c452c639c3165f43d5a1a6d5f579bdecf638beb040b12e0ad) | — | — | [`0x430b14…`](https://lasna.reactscan.net/tx/0x430b146985b80d9979fbf207d878506b0915eb49231ee4f60c3cd2c2b58b03b8) |
| 25 | expired | [`0x430b14…`](https://lasna.reactscan.net/tx/0x430b146985b80d9979fbf207d878506b0915eb49231ee4f60c3cd2c2b58b03b8) | [`0xf511c5…`](https://sepolia.basescan.org/tx/0xf511c501f35ffc8905e7d8bfbc9eee8910b43ecc6a2897ccdb2714429cca06e2) | — | — | [`0x3f61d8…`](https://lasna.reactscan.net/tx/0x3f61d88bfe8fc52534cb91271a968510e0a84d57f69bc3ad7dcba40d183669eb) |
| 26 | expired | [`0x3f61d8…`](https://lasna.reactscan.net/tx/0x3f61d88bfe8fc52534cb91271a968510e0a84d57f69bc3ad7dcba40d183669eb) | [`0xd5f0cb…`](https://sepolia.basescan.org/tx/0xd5f0cba06b17408695bd63c6c2a14737af3b1f41e3ea58070a87c24648353018) | — | — | [`0x310c41…`](https://lasna.reactscan.net/tx/0x310c412bb429399211d33a725f7df63bf66f6ef70e2fbf9923febbf1a6b5d94f) |
| 27 | expired | [`0x310c41…`](https://lasna.reactscan.net/tx/0x310c412bb429399211d33a725f7df63bf66f6ef70e2fbf9923febbf1a6b5d94f) | [`0xe467c9…`](https://sepolia.basescan.org/tx/0xe467c93b6722979becd9d499b1f7d14efc663c412ce3113070079de0a5a47999) | — | — | [`0xcb9b3b…`](https://lasna.reactscan.net/tx/0xcb9b3bc3be0f133fd052b863af348910869c9a0f99f250b7760a48ca2cf35b54) |
| 28 | expired | [`0xcb9b3b…`](https://lasna.reactscan.net/tx/0xcb9b3bc3be0f133fd052b863af348910869c9a0f99f250b7760a48ca2cf35b54) | [`0xa7c66d…`](https://sepolia.basescan.org/tx/0xa7c66dd905cbf24ae952a92e34b3b3b3c81dc8f4b404ca8bdebce549bfce4f2f) | — | — | [`0xf8dc5f…`](https://lasna.reactscan.net/tx/0xf8dc5fd98a7f22546a8889da7722683654354419f908097557a3cad1284da5d0) |
| 29 | expired | [`0xf8dc5f…`](https://lasna.reactscan.net/tx/0xf8dc5fd98a7f22546a8889da7722683654354419f908097557a3cad1284da5d0) | [`0x6de3ad…`](https://sepolia.basescan.org/tx/0x6de3adf81e7b2f6d1014a917653e7fe596f85eb6429a67b5a4cb90a2c49c9a14) | — | — | [`0x52d85b…`](https://lasna.reactscan.net/tx/0x52d85b3859c8effd3b7e8ba3f202b316fd39ab6d91b2c402167ecc579ca13551) |
| 30 | expired | [`0x52d85b…`](https://lasna.reactscan.net/tx/0x52d85b3859c8effd3b7e8ba3f202b316fd39ab6d91b2c402167ecc579ca13551) | [`0x9cb906…`](https://sepolia.basescan.org/tx/0x9cb906d58aa304bf7cf05dae4bdfdeb71b144acb0ade1740424c24b0ac63f4ab) | — | — | [`0x71bf97…`](https://lasna.reactscan.net/tx/0x71bf979deb54c13525b3e6ac689276862c4fc6c6a34688578e7d003b3f0e0f90) |
| 31 | expired | [`0x71bf97…`](https://lasna.reactscan.net/tx/0x71bf979deb54c13525b3e6ac689276862c4fc6c6a34688578e7d003b3f0e0f90) | [`0x59516b…`](https://sepolia.basescan.org/tx/0x59516b880d5bedfd80cc67d7cefeddb2c9419e204e24263f3b089e84225f71b4) | — | — | [`0x3d3e45…`](https://lasna.reactscan.net/tx/0x3d3e4573b32d6ef19503d9e1146be8306710164913cd55100563ac7dc3d4ce2d) |
| 32 | expired | [`0x3d3e45…`](https://lasna.reactscan.net/tx/0x3d3e4573b32d6ef19503d9e1146be8306710164913cd55100563ac7dc3d4ce2d) | [`0x5813b0…`](https://sepolia.basescan.org/tx/0x5813b0d16257f695df2a265b85e31e0f01484d8bf2349ef3c37e8dc3977c5273) | — | — | [`0x3798f4…`](https://lasna.reactscan.net/tx/0x3798f473e7f6ee8a80c5d80e5bd31589523b3f92f138129956de7f9771ae2133) |
| 33 | expired | [`0x3798f4…`](https://lasna.reactscan.net/tx/0x3798f473e7f6ee8a80c5d80e5bd31589523b3f92f138129956de7f9771ae2133) | [`0xc315a1…`](https://sepolia.basescan.org/tx/0xc315a16bd62c8efe63e62f467f6a90ff5695220ef89837a91994d671f96b1e8e) | — | — | [`0xae8179…`](https://lasna.reactscan.net/tx/0xae8179130d94ddaa07d58283dc900acd5858837fdd08d5c1e4a24e80c8bb131f) |
| 34 | expired | [`0xae8179…`](https://lasna.reactscan.net/tx/0xae8179130d94ddaa07d58283dc900acd5858837fdd08d5c1e4a24e80c8bb131f) | [`0x10535f…`](https://sepolia.basescan.org/tx/0x10535fde33541d462b61dada9aa1c2c4fc9658502d08bb34e1bed786806f38bf) | — | — | [`0x11cddb…`](https://lasna.reactscan.net/tx/0x11cddb6d82fb80ed1b4964b2b637f3ff1a6d0bc2f23b648544bd6f9cb56dccab) |
| 35 | expired | [`0x11cddb…`](https://lasna.reactscan.net/tx/0x11cddb6d82fb80ed1b4964b2b637f3ff1a6d0bc2f23b648544bd6f9cb56dccab) | [`0xdb4ee6…`](https://sepolia.basescan.org/tx/0xdb4ee686a1209ee710250b817fb0d41551a76aa86dea706cf70cd2b29b8e95e8) | — | — | [`0xba53fc…`](https://lasna.reactscan.net/tx/0xba53fc8ce0f443cf1e0c8b16d0d0a81a9010cfd0410ac1654284013e682a20dd) |
| 36 | expired | [`0xba53fc…`](https://lasna.reactscan.net/tx/0xba53fc8ce0f443cf1e0c8b16d0d0a81a9010cfd0410ac1654284013e682a20dd) | [`0xa07725…`](https://sepolia.basescan.org/tx/0xa0772549098ed0982da620b08c981bd480e19c4b8e106c79d2e07375e9968168) | — | — | [`0xa3af81…`](https://lasna.reactscan.net/tx/0xa3af81475d65f344aa07698b24bbc75a12be1e24b11a8af2ce2501005fd04dd0) |
| 37 | expired | [`0xa3af81…`](https://lasna.reactscan.net/tx/0xa3af81475d65f344aa07698b24bbc75a12be1e24b11a8af2ce2501005fd04dd0) | [`0xb6172c…`](https://sepolia.basescan.org/tx/0xb6172cc1fa9d3ab5f15c64770119b37d9a2a0175363079a8ba9a2d11437299c2) | — | — | [`0x1cd350…`](https://lasna.reactscan.net/tx/0x1cd350adc5031ab27aa4f9e1f8c459be73e2550ebb3cf19ce3324f914475f6ef) |
| 38 | expired | [`0x1cd350…`](https://lasna.reactscan.net/tx/0x1cd350adc5031ab27aa4f9e1f8c459be73e2550ebb3cf19ce3324f914475f6ef) | [`0xdf9e76…`](https://sepolia.basescan.org/tx/0xdf9e764ec3168f72f5e951d1f7121327d33cbf8e7736b2eed9a0aa40018d5acc) | — | — | [`0x718aa3…`](https://lasna.reactscan.net/tx/0x718aa30ffd6c7fae4a8a1c3da0e7533c6b37e1535a3e07194fbd66c5f6a05530) |
| 39 | expired | [`0x718aa3…`](https://lasna.reactscan.net/tx/0x718aa30ffd6c7fae4a8a1c3da0e7533c6b37e1535a3e07194fbd66c5f6a05530) | [`0xc1cffc…`](https://sepolia.basescan.org/tx/0xc1cffc30e5464d0e00486b4105ea12d9e50e8f52de34dd847675628659b18b27) | — | — | [`0x7235c5…`](https://lasna.reactscan.net/tx/0x7235c588d0f703d0002e901dab6e685aec6c6f3fec3ef0b5788bbda340116859) |
| 40 | expired | [`0x7235c5…`](https://lasna.reactscan.net/tx/0x7235c588d0f703d0002e901dab6e685aec6c6f3fec3ef0b5788bbda340116859) | [`0x7d061c…`](https://sepolia.basescan.org/tx/0x7d061c19e8432e3c75ced461f1dc584bb3c8465dd216309426231c94e6e42b71) | — | — | [`0x76a1fd…`](https://lasna.reactscan.net/tx/0x76a1fd1d006efd5da525d3d029b57f3fb7e8968a825f18c4c0c78e285d39f8cf) |
| 41 | expired | [`0x76a1fd…`](https://lasna.reactscan.net/tx/0x76a1fd1d006efd5da525d3d029b57f3fb7e8968a825f18c4c0c78e285d39f8cf) | [`0x618d9f…`](https://sepolia.basescan.org/tx/0x618d9f2454a117ed3063a2036ea121e7844578ccadd816669e4c6dd0806d650e) | — | — | [`0x3fe848…`](https://lasna.reactscan.net/tx/0x3fe84831551c6127fa8a59f1c5018706c8cb0dab2fc68bb34e05ec6f6a7c1113) |
| 42 | expired | [`0x3fe848…`](https://lasna.reactscan.net/tx/0x3fe84831551c6127fa8a59f1c5018706c8cb0dab2fc68bb34e05ec6f6a7c1113) | [`0xa63f8d…`](https://sepolia.basescan.org/tx/0xa63f8df19d111b5cc7d2effe6584399ed25ed67e2eaa9758fb15ba8dac1d7612) | — | — | [`0x3a0636…`](https://lasna.reactscan.net/tx/0x3a0636371b152bb5d7a1bfe3a636d5fa25da311369e61a51e74c9acf17ab9eea) |
| 43 | expired | [`0x3a0636…`](https://lasna.reactscan.net/tx/0x3a0636371b152bb5d7a1bfe3a636d5fa25da311369e61a51e74c9acf17ab9eea) | [`0x413aec…`](https://sepolia.basescan.org/tx/0x413aec1c45939ce4e4b2c48d5fac342ba3c8d692b2ec2785440100f567efe2e4) | — | — | [`0xd0510b…`](https://lasna.reactscan.net/tx/0xd0510b9580ba39002b1277adc38371d2d10fba39b4b1913a27074af6d21bc81f) |
| 44 | expired | [`0xd0510b…`](https://lasna.reactscan.net/tx/0xd0510b9580ba39002b1277adc38371d2d10fba39b4b1913a27074af6d21bc81f) | [`0xbbb402…`](https://sepolia.basescan.org/tx/0xbbb40200f1f7745a24710cde9749893e79e8bbd15c9065931efe31bfc3a0c53d) | — | — | [`0xb7c772…`](https://lasna.reactscan.net/tx/0xb7c772e765281953862d200624886c4b3f2f8e9e25beb7559f547e7c9fb1d2e9) |
| 45 | expired | [`0xb7c772…`](https://lasna.reactscan.net/tx/0xb7c772e765281953862d200624886c4b3f2f8e9e25beb7559f547e7c9fb1d2e9) | [`0x5ae7f8…`](https://sepolia.basescan.org/tx/0x5ae7f8a09ae2f4fea4e7a262806e60ed9f412139b028222de4852bc95aefde42) | — | — | [`0x3abb62…`](https://lasna.reactscan.net/tx/0x3abb6258a170728572d0ca84674d52a40b833a3ae2858eadf4f80ab452882548) |
| 46 | expired | [`0x3abb62…`](https://lasna.reactscan.net/tx/0x3abb6258a170728572d0ca84674d52a40b833a3ae2858eadf4f80ab452882548) | [`0x54b19f…`](https://sepolia.basescan.org/tx/0x54b19ff37ac619843a9960ee06362256e27841dd4611bcf6223def426f1afc5f) | — | — | [`0x58ca90…`](https://lasna.reactscan.net/tx/0x58ca9029bd64c3b106914f71b3d63da66b4a67ee6a69166e4d1b81219efd9e22) |
| 47 | expired | [`0x58ca90…`](https://lasna.reactscan.net/tx/0x58ca9029bd64c3b106914f71b3d63da66b4a67ee6a69166e4d1b81219efd9e22) | [`0x0f8b18…`](https://sepolia.basescan.org/tx/0x0f8b18ffd6edcbc31c3ff3708d3d58908d6c4dcaaf7aca14c8ffa0371e3b988c) | — | — | [`0x157a28…`](https://lasna.reactscan.net/tx/0x157a2842cfeedac8b71e6c82bf3d060a8196a4474fbaac2e645b6cdf1c436d8c) |
| 48 | expired | [`0x157a28…`](https://lasna.reactscan.net/tx/0x157a2842cfeedac8b71e6c82bf3d060a8196a4474fbaac2e645b6cdf1c436d8c) | [`0x7c5e07…`](https://sepolia.basescan.org/tx/0x7c5e07e6a532a7830b06409cae0a943d93271362305a4a8583e4f399462f79e4) | — | — | [`0x804f06…`](https://lasna.reactscan.net/tx/0x804f06fefde72d320e1ea9b02e39bb630103084deb9d4a0368de7bdf9f472de5) |
| 49 | expired | [`0x804f06…`](https://lasna.reactscan.net/tx/0x804f06fefde72d320e1ea9b02e39bb630103084deb9d4a0368de7bdf9f472de5) | [`0x26a45c…`](https://sepolia.basescan.org/tx/0x26a45c1f12471de51603240ba7ee66abf97f205c1b9b70eaf44b0c4b90a15748) | — | — | [`0xf6bd90…`](https://lasna.reactscan.net/tx/0xf6bd9085618af997108a716d6e9dcb7cfe926770dd9919b5280dbd741b134a14) |
| 50 | expired | [`0xf6bd90…`](https://lasna.reactscan.net/tx/0xf6bd9085618af997108a716d6e9dcb7cfe926770dd9919b5280dbd741b134a14) | [`0x4f85f2…`](https://sepolia.basescan.org/tx/0x4f85f22fa13777514ae752b91d9b6a37352498246258eef5b30c1c11babd8ccd) | — | — | [`0xb147a3…`](https://lasna.reactscan.net/tx/0xb147a3659ac3ff68e8f109ded91b74ad2ec23f2e369e09d554f25a28e93b7b89) |
| 51 | expired | [`0xb147a3…`](https://lasna.reactscan.net/tx/0xb147a3659ac3ff68e8f109ded91b74ad2ec23f2e369e09d554f25a28e93b7b89) | [`0x4520d4…`](https://sepolia.basescan.org/tx/0x4520d4b3dd97f4397b7a9bcb41de46e1b6216288e852ae18bb43f9d9284fa9a5) | — | — | [`0xeb9e88…`](https://lasna.reactscan.net/tx/0xeb9e88b603be7ee33a99d0d1ef775b5ce4882ec6d73ba8423c0cba9f93d8a7cf) |
| 52 | expired | [`0xeb9e88…`](https://lasna.reactscan.net/tx/0xeb9e88b603be7ee33a99d0d1ef775b5ce4882ec6d73ba8423c0cba9f93d8a7cf) | [`0x79e671…`](https://sepolia.basescan.org/tx/0x79e67176565b98344dee83f4524e899f4c0f171cda5012d0a083130c7496b740) | — | — | [`0x2ce4c9…`](https://lasna.reactscan.net/tx/0x2ce4c9b1fe4b72520536c28c3a693a7d33c16a9a831dae41b31c340d700c7796) |
| 53 | expired | [`0x2ce4c9…`](https://lasna.reactscan.net/tx/0x2ce4c9b1fe4b72520536c28c3a693a7d33c16a9a831dae41b31c340d700c7796) | [`0x67bc50…`](https://sepolia.basescan.org/tx/0x67bc50631cb33dc8c1daab8beb9f639882ca9d101655fd5bbdbe6248b183eeec) | — | — | [`0x6fbbc7…`](https://lasna.reactscan.net/tx/0x6fbbc79c8518149d35f11ddd07a43f75df1135b7f0f2631b52a6a6437613ea36) |
| 54 | expired | [`0x6fbbc7…`](https://lasna.reactscan.net/tx/0x6fbbc79c8518149d35f11ddd07a43f75df1135b7f0f2631b52a6a6437613ea36) | [`0x06bc7a…`](https://sepolia.basescan.org/tx/0x06bc7ad8c176c4848eda087065d19bdadcd6a72438859f6ca0abbafc6aeed41f) | — | — | [`0x71bee1…`](https://lasna.reactscan.net/tx/0x71bee1ebf3d6855d8f3cbd5563bc1cbf30a180a82c17f7bc5b5a8a3b05238ddb) |
| 55 | expired | [`0x71bee1…`](https://lasna.reactscan.net/tx/0x71bee1ebf3d6855d8f3cbd5563bc1cbf30a180a82c17f7bc5b5a8a3b05238ddb) | [`0x965bc9…`](https://sepolia.basescan.org/tx/0x965bc96c7db9bb3148cea593fe207ac0e106de257f94942cb950200933ab4042) | — | — | [`0x0f2141…`](https://lasna.reactscan.net/tx/0x0f2141529623d6ee9a1bca4cdb2633740d4c39e3c1cb8c723d7730ef67c73a10) |
| 56 | expired | [`0x0f2141…`](https://lasna.reactscan.net/tx/0x0f2141529623d6ee9a1bca4cdb2633740d4c39e3c1cb8c723d7730ef67c73a10) | [`0x1d5607…`](https://sepolia.basescan.org/tx/0x1d56078ea355a25484744356d32b098cb3a02d398d912211634eedf7691ffc23) | — | — | [`0xa0839f…`](https://lasna.reactscan.net/tx/0xa0839f370578fc53978476475377dc3f75baf550bd1307b7f9518ab099ab087a) |
| 57 | expired | [`0xa0839f…`](https://lasna.reactscan.net/tx/0xa0839f370578fc53978476475377dc3f75baf550bd1307b7f9518ab099ab087a) | [`0x607620…`](https://sepolia.basescan.org/tx/0x607620996966478c1002f1079c0ebb87f177284c49076b05b34886374448180c) | — | — | [`0xbd2157…`](https://lasna.reactscan.net/tx/0xbd2157b58bce6262ab4fafe646a3f7f65447f99529c56fd570e3d73a42215f26) |
| 58 | expired | [`0xbd2157…`](https://lasna.reactscan.net/tx/0xbd2157b58bce6262ab4fafe646a3f7f65447f99529c56fd570e3d73a42215f26) | [`0x401640…`](https://sepolia.basescan.org/tx/0x4016405c243cab20b2d5970209630e00590abe18815467e82ebc8b62d2d9b693) | — | — | [`0xb7060e…`](https://lasna.reactscan.net/tx/0xb7060e34f557ffb4ef41a28306f73dc3706cbc8720fe47f1a384c4d34434f5c3) |
| 59 | expired | [`0xb7060e…`](https://lasna.reactscan.net/tx/0xb7060e34f557ffb4ef41a28306f73dc3706cbc8720fe47f1a384c4d34434f5c3) | [`0x68b57a…`](https://sepolia.basescan.org/tx/0x68b57aa8efad9051b2fb988db9625ed6940940b323e80b36bd66e8dd2e4854a0) | — | — | [`0x7f5d2c…`](https://lasna.reactscan.net/tx/0x7f5d2c11a412e722c23d3748bfe4fe9e887124174bbad8188baee5f6ff2609a9) |
| 60 | expired | [`0x7f5d2c…`](https://lasna.reactscan.net/tx/0x7f5d2c11a412e722c23d3748bfe4fe9e887124174bbad8188baee5f6ff2609a9) | [`0x6d2cc6…`](https://sepolia.basescan.org/tx/0x6d2cc6f2ebdac41eb9b438ff17346c7a95600c653069590bcc245856f216d057) | — | — | [`0xb076e2…`](https://lasna.reactscan.net/tx/0xb076e2c70a1f98886b15330c522d888953c9b2860ba5a9adbbbd387da0bc14b9) |
| 61 | expired | [`0xb076e2…`](https://lasna.reactscan.net/tx/0xb076e2c70a1f98886b15330c522d888953c9b2860ba5a9adbbbd387da0bc14b9) | [`0xc8b306…`](https://sepolia.basescan.org/tx/0xc8b306896ef147964ef2bce0c7bd22be81f0ea9a9c14af5d24a165f7917e653c) | — | — | [`0xbc75be…`](https://lasna.reactscan.net/tx/0xbc75beb671583de40405a8f4a39aabc0a411068908a152fc4a95b6e42e43f9f7) |
| 62 | expired | [`0xbc75be…`](https://lasna.reactscan.net/tx/0xbc75beb671583de40405a8f4a39aabc0a411068908a152fc4a95b6e42e43f9f7) | [`0xdf0a4d…`](https://sepolia.basescan.org/tx/0xdf0a4dfa346002bb98185f03285fd1d079a217499a2ccafd2b9d3ddd27f92474) | — | — | [`0x4a5005…`](https://lasna.reactscan.net/tx/0x4a5005c479c9898f4418ba866cfeaac15f709fb5666a36a5a4520e4b79bd0660) |
| 63 | expired | [`0x4a5005…`](https://lasna.reactscan.net/tx/0x4a5005c479c9898f4418ba866cfeaac15f709fb5666a36a5a4520e4b79bd0660) | [`0xb667be…`](https://sepolia.basescan.org/tx/0xb667befa621bbbb7550bf9ab1792f81c5384a45ab680da6a5ca15943d6171b2e) | — | — | [`0x12c72f…`](https://lasna.reactscan.net/tx/0x12c72ff7605b32d73e301d7527e79bfff8c3afa35ae5a80ad9dbb0a427acd830) |
| 64 | expired | [`0x12c72f…`](https://lasna.reactscan.net/tx/0x12c72ff7605b32d73e301d7527e79bfff8c3afa35ae5a80ad9dbb0a427acd830) | [`0xf3c8e8…`](https://sepolia.basescan.org/tx/0xf3c8e8b51c6c0a90b421860b1e2fb356a588e60b14aecdb7ad8c7190c092e340) | — | — | [`0x3b19ad…`](https://lasna.reactscan.net/tx/0x3b19adfa3301eb1c3774e2bb0bf6cb061ed629576547f6dde328c001987da303) |
| 65 | no_trade | [`0x3b19ad…`](https://lasna.reactscan.net/tx/0x3b19adfa3301eb1c3774e2bb0bf6cb061ed629576547f6dde328c001987da303) | [`0x480cd6…`](https://sepolia.basescan.org/tx/0x480cd6ee35949ec372208614d94797d3dc1056e4eb2cd57788a073a42f3268e6) | [`0x04febd…`](https://sepolia.basescan.org/tx/0x04febd2c8f6a6fc0fef0361065fa5ce76138ba213f00607b0346a20b4678aeaf) | [`0x52a073…`](https://lasna.reactscan.net/tx/0x52a0732c35b488fd42c5a0d9f7b8d40bf21445740fcfcff79e7d36d6a9502005) | [`0x52a073…`](https://lasna.reactscan.net/tx/0x52a0732c35b488fd42c5a0d9f7b8d40bf21445740fcfcff79e7d36d6a9502005) |
| 66 | no_trade | [`0x789ab2…`](https://lasna.reactscan.net/tx/0x789ab21f4dee02eb96a9ce8cb713e58c881fb8df58e6b8a3a0d334d8cea99588) | [`0x7d114a…`](https://sepolia.basescan.org/tx/0x7d114ab4759171fcf66ad3363272ee9ee66379fcbae6b4b4dce12401fb485925) | [`0xd89b53…`](https://sepolia.basescan.org/tx/0xd89b534c8cbac7c3d59bd45037a4ef0aff2fa6aafef91d081f630c068ebd3f41) | [`0x07b3df…`](https://lasna.reactscan.net/tx/0x07b3dfe9d7cb5293b5f9ae9ff1039f87682f0542f50bf813dd6a31731280fcbe) | [`0x07b3df…`](https://lasna.reactscan.net/tx/0x07b3dfe9d7cb5293b5f9ae9ff1039f87682f0542f50bf813dd6a31731280fcbe) |
| 67 | expired | [`0x49e0c0…`](https://lasna.reactscan.net/tx/0x49e0c083532f751488d6995c262cf0f3373a865a1e2f27cc0e24e68846498eee) | [`0x5a9c49…`](https://sepolia.basescan.org/tx/0x5a9c495cd0d0d22763210ca8fd7e94b16928d1e4c387d9951dd27fbaef3885c3) | — | — | [`0x4c695d…`](https://lasna.reactscan.net/tx/0x4c695d61c186c5cc97a337daf52c0d0d748ba803a4937fb2bdd11df1d49ea4d7) |
| 68 | expired | [`0x4c695d…`](https://lasna.reactscan.net/tx/0x4c695d61c186c5cc97a337daf52c0d0d748ba803a4937fb2bdd11df1d49ea4d7) | [`0xe9ad30…`](https://sepolia.basescan.org/tx/0xe9ad3054d4d61dbaf898a577f038033d6f6c33e96adc8e9c9752d497c85d9a2c) | — | — | [`0xb75586…`](https://lasna.reactscan.net/tx/0xb75586483d31837fcc421d725027f2ecd2b5fc84ba8e9b929c0eb9c5b46f3cf1) |
| 69 | expired | [`0xb75586…`](https://lasna.reactscan.net/tx/0xb75586483d31837fcc421d725027f2ecd2b5fc84ba8e9b929c0eb9c5b46f3cf1) | [`0x412c58…`](https://sepolia.basescan.org/tx/0x412c58e64a2ca0bdf56bbd71047dfff1ede2b2c3684ec7344076fae87985ed71) | — | — | [`0x587047…`](https://lasna.reactscan.net/tx/0x587047f6884666c4895c1ddf75f6502a546550d537268e813ea84f08223caf80) |
| 70 | expired | [`0x587047…`](https://lasna.reactscan.net/tx/0x587047f6884666c4895c1ddf75f6502a546550d537268e813ea84f08223caf80) | [`0xf0fda9…`](https://sepolia.basescan.org/tx/0xf0fda993630675244e15e05b692effdc66784d030a9d9815b4ec47dda36c4d75) | — | — | [`0xf57e1b…`](https://lasna.reactscan.net/tx/0xf57e1bce7b2e597a9e93b0e4e441c47b0d9e874531952f27978ec603469517fb) |
| 71 | expired | [`0xf57e1b…`](https://lasna.reactscan.net/tx/0xf57e1bce7b2e597a9e93b0e4e441c47b0d9e874531952f27978ec603469517fb) | [`0x2f78ab…`](https://sepolia.basescan.org/tx/0x2f78ab87f55e20eb2cdf6ba367600a0e692f454aae0f6fe8f1b47d4297998e24) | — | — | [`0xe013d3…`](https://lasna.reactscan.net/tx/0xe013d3b9c4feb56993686612cd59612779c67528856de6ae175c30bd479b18c8) |
| 72 | expired | [`0xe013d3…`](https://lasna.reactscan.net/tx/0xe013d3b9c4feb56993686612cd59612779c67528856de6ae175c30bd479b18c8) | [`0x2db14a…`](https://sepolia.basescan.org/tx/0x2db14a8516f74ea2c11b17eff55ec1840ca9d215fa91818de4d35a102522625e) | — | — | [`0x2139aa…`](https://lasna.reactscan.net/tx/0x2139aafe14ab7514bc4f9425f896727d5cc531757baa38c9ada29903304fe090) |
| 73 | expired | [`0x2139aa…`](https://lasna.reactscan.net/tx/0x2139aafe14ab7514bc4f9425f896727d5cc531757baa38c9ada29903304fe090) | [`0x73af86…`](https://sepolia.basescan.org/tx/0x73af86126312a445a9a0a215593259b8d810089e33f521ae641f0abc350c0ede) | — | — | [`0x41304b…`](https://lasna.reactscan.net/tx/0x41304b56d52fb2fa2d2d68048944ed8e378a7c3fc19dfc8d60e20154ecd3fd2c) |
| 74 | expired | [`0x41304b…`](https://lasna.reactscan.net/tx/0x41304b56d52fb2fa2d2d68048944ed8e378a7c3fc19dfc8d60e20154ecd3fd2c) | [`0x00f5b2…`](https://sepolia.basescan.org/tx/0x00f5b25a61fcd50a05575f5e0444284d75177ca729a91452f6543045975e8fbf) | — | — | [`0x84b91e…`](https://lasna.reactscan.net/tx/0x84b91e9f42a21fe0a1157bb6a8fe89fcf8e60b67312198f9c0865c9d4d3c3941) |
| 75 | expired | [`0x84b91e…`](https://lasna.reactscan.net/tx/0x84b91e9f42a21fe0a1157bb6a8fe89fcf8e60b67312198f9c0865c9d4d3c3941) | [`0x8a8162…`](https://sepolia.basescan.org/tx/0x8a8162867e8e5a0b6a603944d1afadb0e0fcecc6f1446290104cc67f581f858f) | — | — | [`0x6175c0…`](https://lasna.reactscan.net/tx/0x6175c024f839df0b780a2c3d184aa44addfd4c3df58621a7c7bfb329bb98da5b) |
| 76 | expired | [`0x6175c0…`](https://lasna.reactscan.net/tx/0x6175c024f839df0b780a2c3d184aa44addfd4c3df58621a7c7bfb329bb98da5b) | [`0x5b662d…`](https://sepolia.basescan.org/tx/0x5b662dac07783649e20c0d2eefbcd2d60cf2bb66cc774099948bbdd6cfe688de) | — | — | [`0xf10373…`](https://lasna.reactscan.net/tx/0xf10373118c0d30bef4dd209e8aa7ae5066f59e91b5885dff5930d534e98f3a1c) |
| 77 | expired | [`0xf10373…`](https://lasna.reactscan.net/tx/0xf10373118c0d30bef4dd209e8aa7ae5066f59e91b5885dff5930d534e98f3a1c) | [`0x01a17a…`](https://sepolia.basescan.org/tx/0x01a17acc3118b4ee5b17a5a1ed5217c980ae228dcf1b98eb5377be8d034d73c7) | — | — | [`0x11e55e…`](https://lasna.reactscan.net/tx/0x11e55e9fa71568d3934586ae28c5d82e3e855b7535222285c6f7ec3cafb4d43c) |
| 78 | expired | [`0x11e55e…`](https://lasna.reactscan.net/tx/0x11e55e9fa71568d3934586ae28c5d82e3e855b7535222285c6f7ec3cafb4d43c) | [`0xf75f7c…`](https://sepolia.basescan.org/tx/0xf75f7c543669b6b8a81c0c3ec533dc899a80ea2494428ef42b2c46c6d7b5463b) | — | — | [`0x412d3c…`](https://lasna.reactscan.net/tx/0x412d3c4cc915b1242945831c95af41555f4631133ae88462b0ad0c467ebc3b46) |
| 79 | expired | [`0x412d3c…`](https://lasna.reactscan.net/tx/0x412d3c4cc915b1242945831c95af41555f4631133ae88462b0ad0c467ebc3b46) | [`0xb8b9d0…`](https://sepolia.basescan.org/tx/0xb8b9d054aa72a99b8fe1c56a4fb7a5e13cf7245b17a099714fc42615800b6991) | — | — | [`0x52e146…`](https://lasna.reactscan.net/tx/0x52e146e82359d30ff4f7f93fa89d26e34b57a4f9a41287760764ca1d9c42e600) |
| 80 | expired | [`0x52e146…`](https://lasna.reactscan.net/tx/0x52e146e82359d30ff4f7f93fa89d26e34b57a4f9a41287760764ca1d9c42e600) | [`0x0a0970…`](https://sepolia.basescan.org/tx/0x0a0970276f9e6ef02234f54389e0ace21e469f4d290c8335f1e20e01aa4507be) | — | — | [`0x77280e…`](https://lasna.reactscan.net/tx/0x77280e524ef3a34bcaf522f8e8b7d8c855c53267392803694ecae507bdaffa91) |
| 81 | expired | [`0x77280e…`](https://lasna.reactscan.net/tx/0x77280e524ef3a34bcaf522f8e8b7d8c855c53267392803694ecae507bdaffa91) | [`0x14153f…`](https://sepolia.basescan.org/tx/0x14153fe40ff56665bdcd2237dd4cfa37321be065dcd383ffb3577d3adae7ce9a) | — | — | [`0xf94d74…`](https://lasna.reactscan.net/tx/0xf94d74691a799d14083720fbb7222fa95e4421dc49454693fd90403ae16b38f4) |
| 82 | expired | [`0xf94d74…`](https://lasna.reactscan.net/tx/0xf94d74691a799d14083720fbb7222fa95e4421dc49454693fd90403ae16b38f4) | [`0x38135b…`](https://sepolia.basescan.org/tx/0x38135b72c496f252a2268558157f391376a55189e0e635c71ad588428dacb886) | — | — | [`0xb47aee…`](https://lasna.reactscan.net/tx/0xb47aee1eb2afd23d8ed23d087b709546883162dad793cf03b94da7f0504a0403) |
| 83 | expired | [`0xb47aee…`](https://lasna.reactscan.net/tx/0xb47aee1eb2afd23d8ed23d087b709546883162dad793cf03b94da7f0504a0403) | [`0x60fe97…`](https://sepolia.basescan.org/tx/0x60fe970b96a612208fc82a148d392a412a0cc7cf050e8a0406fe438e2436d11f) | — | — | [`0xafbccb…`](https://lasna.reactscan.net/tx/0xafbccbc1a12830620b1b7493d0314f26f6fb9f6cd44908b8631140c0ff812dcd) |
| 84 | expired | [`0xafbccb…`](https://lasna.reactscan.net/tx/0xafbccbc1a12830620b1b7493d0314f26f6fb9f6cd44908b8631140c0ff812dcd) | [`0x8e6c68…`](https://sepolia.basescan.org/tx/0x8e6c68a780c05815e8f98bbd963d86d83dfc21daa69f8df1f1401b79a8fcecf4) | — | — | [`0x2fc902…`](https://lasna.reactscan.net/tx/0x2fc902ceb97244a32e4802c6489b0872a1cdba5878b2086a59d4d0701c71a152) |
| 85 | expired | [`0x2fc902…`](https://lasna.reactscan.net/tx/0x2fc902ceb97244a32e4802c6489b0872a1cdba5878b2086a59d4d0701c71a152) | [`0x8c0f47…`](https://sepolia.basescan.org/tx/0x8c0f476010e14e9128ebe03a891d80cf53365a6674cfa04682b46899071817a2) | — | — | [`0xcb32b5…`](https://lasna.reactscan.net/tx/0xcb32b576064c79a4babbdc0cbd135a08d0610731f959c1b6d7a534237ad70e39) |
| 86 | expired | [`0xcb32b5…`](https://lasna.reactscan.net/tx/0xcb32b576064c79a4babbdc0cbd135a08d0610731f959c1b6d7a534237ad70e39) | [`0xfe5222…`](https://sepolia.basescan.org/tx/0xfe5222273aad3d6b549255bd512487e5863591e0bef6e38241fb0647c592a682) | — | — | [`0x9d9254…`](https://lasna.reactscan.net/tx/0x9d92548b198deca6c36039c1aefe12626cfa3a17675d83c89346ffb4a7b99681) |
| 87 | expired | [`0x9d9254…`](https://lasna.reactscan.net/tx/0x9d92548b198deca6c36039c1aefe12626cfa3a17675d83c89346ffb4a7b99681) | [`0x055620…`](https://sepolia.basescan.org/tx/0x05562071e6b34a6a1fdcc21e1bf9304c17bc43b822f17ddfac05ffa77f411199) | — | — | [`0xc3919b…`](https://lasna.reactscan.net/tx/0xc3919b629b7c15eacc1112b8d5aa95009122efefdb5fbec8b7f3c68c0a302dfa) |
| 88 | expired | [`0xc3919b…`](https://lasna.reactscan.net/tx/0xc3919b629b7c15eacc1112b8d5aa95009122efefdb5fbec8b7f3c68c0a302dfa) | [`0x4ad924…`](https://sepolia.basescan.org/tx/0x4ad92450dba88db59731e3ab74666dfcc08f09fd6f5902883751eab2f421c024) | — | — | [`0x6425b3…`](https://lasna.reactscan.net/tx/0x6425b3f0741c0298cb668b1d9eec9a512298b0674a406aaca752e128ba26a022) |
| 89 | expired | [`0x6425b3…`](https://lasna.reactscan.net/tx/0x6425b3f0741c0298cb668b1d9eec9a512298b0674a406aaca752e128ba26a022) | [`0xeec3c5…`](https://sepolia.basescan.org/tx/0xeec3c597291c1dd6bffa0e8e2b47826af13e5daa80b7e8375d7730e7ee7efd39) | — | — | [`0x59b06b…`](https://lasna.reactscan.net/tx/0x59b06b46428c80339d032047c07abda655f141c174b873ef970ecb07d52a6a17) |
| 90 | expired | [`0x59b06b…`](https://lasna.reactscan.net/tx/0x59b06b46428c80339d032047c07abda655f141c174b873ef970ecb07d52a6a17) | [`0x7ad206…`](https://sepolia.basescan.org/tx/0x7ad2063aa5bcc564f440f4a1e4121a56877fc5cb8da6926bfaa7ea78a7c252a7) | — | — | [`0x6b8a8c…`](https://lasna.reactscan.net/tx/0x6b8a8c3cfa8d1474e187f8a6e32f3bb584936cdca903f7218b0de4e0a38dac67) |
| 91 | expired | [`0x6b8a8c…`](https://lasna.reactscan.net/tx/0x6b8a8c3cfa8d1474e187f8a6e32f3bb584936cdca903f7218b0de4e0a38dac67) | [`0x669490…`](https://sepolia.basescan.org/tx/0x669490c23c5c7f5b4db0c43b15433a50afb1f86ab30740ee4e597baad6a3cb93) | — | — | [`0x04b4c1…`](https://lasna.reactscan.net/tx/0x04b4c1384d4844fa98f05f524e3a7db6ae09c144a636961b804a58ccf8cbf204) |
| 92 | expired | [`0x04b4c1…`](https://lasna.reactscan.net/tx/0x04b4c1384d4844fa98f05f524e3a7db6ae09c144a636961b804a58ccf8cbf204) | [`0xb590e6…`](https://sepolia.basescan.org/tx/0xb590e6d7d03677cc778f2a8219e57e1141f17bdc72525c9735d0b5c8abc70bb7) | — | — | [`0x1fb995…`](https://lasna.reactscan.net/tx/0x1fb995212840da15009795ecc69e058f804b3d0bab9d6e51e386f219aefe8ead) |
| 93 | expired | [`0x1fb995…`](https://lasna.reactscan.net/tx/0x1fb995212840da15009795ecc69e058f804b3d0bab9d6e51e386f219aefe8ead) | [`0x70423a…`](https://sepolia.basescan.org/tx/0x70423ab7b14ee5df2d227784b2cd8b2027e67c638dcd068cd0d45505ddbccb3f) | — | — | [`0x77616d…`](https://lasna.reactscan.net/tx/0x77616d24906f986f5fc96fc65f260c12dba72b8f900336e9dea70a8524e6c087) |
| 94 | expired | [`0x77616d…`](https://lasna.reactscan.net/tx/0x77616d24906f986f5fc96fc65f260c12dba72b8f900336e9dea70a8524e6c087) | [`0xcc3834…`](https://sepolia.basescan.org/tx/0xcc3834e48f51a6eaf40ba53be5509a8aa44b64b6b70e06eecbf692ccd4c1d550) | — | — | [`0x46a4cd…`](https://lasna.reactscan.net/tx/0x46a4cdd40584923ad176b10a44f4d23ac5686322806391ced92bacc7b78ede2d) |
| 95 | expired | [`0x46a4cd…`](https://lasna.reactscan.net/tx/0x46a4cdd40584923ad176b10a44f4d23ac5686322806391ced92bacc7b78ede2d) | [`0xc97296…`](https://sepolia.basescan.org/tx/0xc9729669fec42c4f7814907a237b130d2f27b19c75d7a51e1baa13df5cb2aa55) | — | — | [`0xa5f2ee…`](https://lasna.reactscan.net/tx/0xa5f2ee58cd0b5d83b3896214efe404c053385f7da03771914b30ee62d695e682) |
| 96 | expired | [`0xa5f2ee…`](https://lasna.reactscan.net/tx/0xa5f2ee58cd0b5d83b3896214efe404c053385f7da03771914b30ee62d695e682) | [`0x90fbec…`](https://sepolia.basescan.org/tx/0x90fbecca084136d6a5624f3ca675f8e05cc0ef80a62221b91b485d3b395d21b7) | — | — | [`0x6dc5c4…`](https://lasna.reactscan.net/tx/0x6dc5c475a4aac7f04f5a7cd1846b693f9feb9ec28715f8bddc4efc29c52e83f0) |
| 97 | expired | [`0x6dc5c4…`](https://lasna.reactscan.net/tx/0x6dc5c475a4aac7f04f5a7cd1846b693f9feb9ec28715f8bddc4efc29c52e83f0) | [`0x920e1b…`](https://sepolia.basescan.org/tx/0x920e1bf3350e22c55b0a56e9657ab01d57086ece7e02267e4f30206ffd56699f) | — | — | [`0xc4c1c6…`](https://lasna.reactscan.net/tx/0xc4c1c6e29ac77dd78df283b0aef432d6f5545abb63ec94633403a512fb9e512f) |
| 98 | expired | [`0xc4c1c6…`](https://lasna.reactscan.net/tx/0xc4c1c6e29ac77dd78df283b0aef432d6f5545abb63ec94633403a512fb9e512f) | [`0xb5abb7…`](https://sepolia.basescan.org/tx/0xb5abb7975222df89a6bc75a6781b71d7b2fbaebfcb40590018fb8ee1c9d3d7fc) | — | — | [`0xb44391…`](https://lasna.reactscan.net/tx/0xb443913872d1884f0238e243b8ea35a99d4125bee02e32a6beb4f4f72055197a) |
| 99 | expired | [`0xb44391…`](https://lasna.reactscan.net/tx/0xb443913872d1884f0238e243b8ea35a99d4125bee02e32a6beb4f4f72055197a) | [`0xb7fef7…`](https://sepolia.basescan.org/tx/0xb7fef7e74c922e8f973c9f858254cd1a4ffbbe260167c37a4e309452c837bd6b) | — | — | [`0xea46de…`](https://lasna.reactscan.net/tx/0xea46dec1c0d8c37da1ff70c6843a1625ca9e3b68e56f07fb9cd231c3857f2162) |
| 100 | expired | [`0xea46de…`](https://lasna.reactscan.net/tx/0xea46dec1c0d8c37da1ff70c6843a1625ca9e3b68e56f07fb9cd231c3857f2162) | [`0x7fb444…`](https://sepolia.basescan.org/tx/0x7fb444fefe5ba8d1a3f1fb54a4e7b76a03f083721f28c4379828fcc53634cd24) | — | — | [`0xcfe88c…`](https://lasna.reactscan.net/tx/0xcfe88c7f73c4a4de8935fc689cc363219b9b4845877e2002809ae42395021030) |
| 101 | expired | [`0xcfe88c…`](https://lasna.reactscan.net/tx/0xcfe88c7f73c4a4de8935fc689cc363219b9b4845877e2002809ae42395021030) | [`0x42f620…`](https://sepolia.basescan.org/tx/0x42f6205451af288357409c3e92bfb0a2784f1403be08370883d035bf0ba85fe8) | — | — | [`0xeabfbe…`](https://lasna.reactscan.net/tx/0xeabfbe4cff21e92d478a802eb2130078af03bb7eb61d6d70d683f0d4115b9dbc) |
| 102 | expired | [`0xeabfbe…`](https://lasna.reactscan.net/tx/0xeabfbe4cff21e92d478a802eb2130078af03bb7eb61d6d70d683f0d4115b9dbc) | [`0x2b9453…`](https://sepolia.basescan.org/tx/0x2b94531a0ce97924e3568f31c923763f1d051499202b272491266aa984d433e3) | — | — | [`0xc4c89a…`](https://lasna.reactscan.net/tx/0xc4c89a72d54edde8eb05d65b4e71d6c3d7b496cba9fa7296bea65913f1b576b3) |
| 103 | expired | [`0xc4c89a…`](https://lasna.reactscan.net/tx/0xc4c89a72d54edde8eb05d65b4e71d6c3d7b496cba9fa7296bea65913f1b576b3) | [`0x815615…`](https://sepolia.basescan.org/tx/0x81561530aaa5b63b215bfa6d3ed6f1ccef6050498a7c6226d0d97c5a0b04f2ee) | — | — | [`0x97cc30…`](https://lasna.reactscan.net/tx/0x97cc30d89ed3685d1d5ddd45e01d65bb08727ea13a86746748cf497c89c5afec) |
| 104 | expired | [`0x97cc30…`](https://lasna.reactscan.net/tx/0x97cc30d89ed3685d1d5ddd45e01d65bb08727ea13a86746748cf497c89c5afec) | [`0x8fbbeb…`](https://sepolia.basescan.org/tx/0x8fbbeb4b3a6a92a238628c701db6f3ddc830e6aa2ea9b273270a6b0fc9945843) | — | — | [`0xac9f71…`](https://lasna.reactscan.net/tx/0xac9f7159a6f5b805e7db2a94b8aa0260e3a6b41716339305d8520d2e10995aa9) |
| 105 | expired | [`0xac9f71…`](https://lasna.reactscan.net/tx/0xac9f7159a6f5b805e7db2a94b8aa0260e3a6b41716339305d8520d2e10995aa9) | [`0x671a4c…`](https://sepolia.basescan.org/tx/0x671a4cd54feee369cdaf814f2629c542873845261b20901e57119faf0eaa0f0f) | — | — | [`0x012bdb…`](https://lasna.reactscan.net/tx/0x012bdbd3ee59e35b6ecf783165f1f15b75e4ef55208825c080bee73e66e453eb) |
| 106 | expired | [`0x012bdb…`](https://lasna.reactscan.net/tx/0x012bdbd3ee59e35b6ecf783165f1f15b75e4ef55208825c080bee73e66e453eb) | [`0x3c8090…`](https://sepolia.basescan.org/tx/0x3c809015f15e4478d7fea099c5710fa7606088a0937a237dd68c83548e6e7a35) | — | — | [`0x675a5b…`](https://lasna.reactscan.net/tx/0x675a5b3a27f38de506143233d0eef709617e60f924cc57ee17859ce7a03fff5d) |
| 107 | expired | [`0x675a5b…`](https://lasna.reactscan.net/tx/0x675a5b3a27f38de506143233d0eef709617e60f924cc57ee17859ce7a03fff5d) | [`0x999531…`](https://sepolia.basescan.org/tx/0x9995312bddb529b8790949b022e92e1aded20b34404ad5b19a35923fed02f12a) | — | — | [`0x10a7fe…`](https://lasna.reactscan.net/tx/0x10a7fe28a8948e59ba014bd577ecd9e7598c1907a6ddff3ffb09a694d1d14de6) |
| 108 | expired | [`0x10a7fe…`](https://lasna.reactscan.net/tx/0x10a7fe28a8948e59ba014bd577ecd9e7598c1907a6ddff3ffb09a694d1d14de6) | [`0xa39c75…`](https://sepolia.basescan.org/tx/0xa39c7570a4d7e5a467bf639132b65e311691313370e7c066fb1b6b6b7c75bff4) | — | — | [`0xa480ba…`](https://lasna.reactscan.net/tx/0xa480ba2fb856765cb2dcb2043a40b0f5fadc320a8077d86d76b886864b47f6be) |
| 109 | expired | [`0xa480ba…`](https://lasna.reactscan.net/tx/0xa480ba2fb856765cb2dcb2043a40b0f5fadc320a8077d86d76b886864b47f6be) | [`0xb37253…`](https://sepolia.basescan.org/tx/0xb37253dd76d63849687456bfd09aca368813313586b890399c49f786ad79d5c9) | — | — | [`0xb259b6…`](https://lasna.reactscan.net/tx/0xb259b6ae01071e45d319e9bbd022ae52fc12633796ffc5cce5b0819d3c8ea6cb) |
| 110 | expired | [`0xb259b6…`](https://lasna.reactscan.net/tx/0xb259b6ae01071e45d319e9bbd022ae52fc12633796ffc5cce5b0819d3c8ea6cb) | [`0x2284d1…`](https://sepolia.basescan.org/tx/0x2284d14d4a721ab64854477a178421c104c094a4ccb3b5b204958b3ec355bab1) | — | — | [`0x8511c9…`](https://lasna.reactscan.net/tx/0x8511c9adfb2b16d8cde01a51077ecc0e79f85c556a81954e9892763542a362c7) |
| 111 | expired | [`0x8511c9…`](https://lasna.reactscan.net/tx/0x8511c9adfb2b16d8cde01a51077ecc0e79f85c556a81954e9892763542a362c7) | [`0x98d1f9…`](https://sepolia.basescan.org/tx/0x98d1f9bb019a3c6a2ac0428afc38a09a63774a5eed4ac2e57fc48d8c1ade7234) | — | — | [`0xefa0ca…`](https://lasna.reactscan.net/tx/0xefa0ca8e0643605e85101f573baf2cf266f82f358ba79f1cfb9ec04795dd2e06) |
| 112 | expired | [`0xefa0ca…`](https://lasna.reactscan.net/tx/0xefa0ca8e0643605e85101f573baf2cf266f82f358ba79f1cfb9ec04795dd2e06) | [`0xe0a111…`](https://sepolia.basescan.org/tx/0xe0a1112f69c08c636382a677e64a707138a580fd6a10bbe5e25f9b365a9c0205) | — | — | [`0x9a8061…`](https://lasna.reactscan.net/tx/0x9a806129f9bcfe5f9ef084c0f77b53ff0c00b5abe4228ec3a78f722b9919343b) |
| 113 | expired | [`0x9a8061…`](https://lasna.reactscan.net/tx/0x9a806129f9bcfe5f9ef084c0f77b53ff0c00b5abe4228ec3a78f722b9919343b) | [`0x839b63…`](https://sepolia.basescan.org/tx/0x839b63c7ef9309cecd0d833066ff17535e9957c10824bdb156fa150c163a46ff) | — | — | [`0x569d78…`](https://lasna.reactscan.net/tx/0x569d78d0fc86044843f57eca4bf997e98d1adc88a425ff63e57489cda8760324) |
| 114 | expired | [`0x569d78…`](https://lasna.reactscan.net/tx/0x569d78d0fc86044843f57eca4bf997e98d1adc88a425ff63e57489cda8760324) | [`0x665a6e…`](https://sepolia.basescan.org/tx/0x665a6e49f319b0d29064ba24c36188ee038b6d3b4f1139fb012640e9c79e1c61) | — | — | [`0xa93f8e…`](https://lasna.reactscan.net/tx/0xa93f8ecd6d69623e83450b653f5f7cdbaf44fbe3b840819e1b34235a20b7cf47) |
| 115 | expired | [`0xa93f8e…`](https://lasna.reactscan.net/tx/0xa93f8ecd6d69623e83450b653f5f7cdbaf44fbe3b840819e1b34235a20b7cf47) | [`0xddcc0d…`](https://sepolia.basescan.org/tx/0xddcc0daf38edd123667408c8c59560309fae64d5b5595f0dd69619f21af74443) | — | — | [`0x918827…`](https://lasna.reactscan.net/tx/0x918827cf0f71425abc9e3a2a87427b64008747cea9aa8723b8f8129e56119d0f) |
| 116 | expired | [`0x918827…`](https://lasna.reactscan.net/tx/0x918827cf0f71425abc9e3a2a87427b64008747cea9aa8723b8f8129e56119d0f) | [`0x9f03e8…`](https://sepolia.basescan.org/tx/0x9f03e882500514e85038c7037dfca9b037f6b754124addeb10bb1feb8e2a3691) | — | — | [`0x94e5ea…`](https://lasna.reactscan.net/tx/0x94e5ea42ea12647ebc8170711baf1482997dbe320745ae32e367d8a12a69057e) |
| 117 | expired | [`0x94e5ea…`](https://lasna.reactscan.net/tx/0x94e5ea42ea12647ebc8170711baf1482997dbe320745ae32e367d8a12a69057e) | [`0xb248cd…`](https://sepolia.basescan.org/tx/0xb248cdfc24bb9e3cf8dd1df2a960211b54ec3a7b421b83aafe4d80fbf2c71e80) | — | — | [`0x4a9b5f…`](https://lasna.reactscan.net/tx/0x4a9b5fe301729a68218e41f467ebc63bfe2bec492e3bb33d1348f93630e601df) |
| 118 | expired | [`0x4a9b5f…`](https://lasna.reactscan.net/tx/0x4a9b5fe301729a68218e41f467ebc63bfe2bec492e3bb33d1348f93630e601df) | [`0xb7edb7…`](https://sepolia.basescan.org/tx/0xb7edb757fb273838b7363083e2f39034bed0d3eb16fef06a7bbada8152cc1447) | — | — | [`0x989d9f…`](https://lasna.reactscan.net/tx/0x989d9f696d27e415adbe0857f91b808aa6faf9ef9ecc737da6bd9d1ccaac998d) |
| 119 | expired | [`0x989d9f…`](https://lasna.reactscan.net/tx/0x989d9f696d27e415adbe0857f91b808aa6faf9ef9ecc737da6bd9d1ccaac998d) | [`0xd3e8b3…`](https://sepolia.basescan.org/tx/0xd3e8b3abd31c3b479d0fae20f9c1349867dd548ed690e304122d40200e9fbc83) | — | — | [`0x95d57c…`](https://lasna.reactscan.net/tx/0x95d57ca682465a30e8a9fc428c8f93e75af7df3ef4a727c124196d974b5b4c09) |
| 120 | expired | [`0x95d57c…`](https://lasna.reactscan.net/tx/0x95d57ca682465a30e8a9fc428c8f93e75af7df3ef4a727c124196d974b5b4c09) | [`0xe4ec36…`](https://sepolia.basescan.org/tx/0xe4ec36d06c63b9110a90ead5975cc63127f6d78105471500c8323b47d419912f) | — | — | [`0x17eea4…`](https://lasna.reactscan.net/tx/0x17eea49369f05b30931acfe2fa95ed1f67ba46611b5da33c5efd2613f0596d84) |
| 121 | expired | [`0x17eea4…`](https://lasna.reactscan.net/tx/0x17eea49369f05b30931acfe2fa95ed1f67ba46611b5da33c5efd2613f0596d84) | [`0x53382d…`](https://sepolia.basescan.org/tx/0x53382d91baa4e0b0a13ef0c4575694e1b92239694fff37437a588bf0156fbfff) | — | — | [`0xa95d2b…`](https://lasna.reactscan.net/tx/0xa95d2bd1bc27268f490d9f9fbea231e352c2db751046e491f7450ed5d2ba085e) |
| 122 | expired | [`0xa95d2b…`](https://lasna.reactscan.net/tx/0xa95d2bd1bc27268f490d9f9fbea231e352c2db751046e491f7450ed5d2ba085e) | [`0xf67ded…`](https://sepolia.basescan.org/tx/0xf67ded76066beb2b7d6fc6c605da5fc83902427e24400feab6d23070f47aaf83) | — | — | [`0x22d7a3…`](https://lasna.reactscan.net/tx/0x22d7a3709bc673688f1705dac3ca21448b34c303157acfb1fb0b6d55cc039123) |
| 123 | expired | [`0x22d7a3…`](https://lasna.reactscan.net/tx/0x22d7a3709bc673688f1705dac3ca21448b34c303157acfb1fb0b6d55cc039123) | [`0xc4036c…`](https://sepolia.basescan.org/tx/0xc4036c2178568296ca8a61cb9c2a0adbeb8a3ef8e291d06c9e0b18e735eeb841) | — | — | [`0x5aa30e…`](https://lasna.reactscan.net/tx/0x5aa30e140dff9d1441f8465ff7c787971b73e7bde1b6036341264741b1ce8eb7) |
| 124 | expired | [`0x5aa30e…`](https://lasna.reactscan.net/tx/0x5aa30e140dff9d1441f8465ff7c787971b73e7bde1b6036341264741b1ce8eb7) | [`0xb18405…`](https://sepolia.basescan.org/tx/0xb18405335bdd75bcdd83b8903f4748b9016b8355ece7a6fddd36d96873492d70) | — | — | [`0xb594f8…`](https://lasna.reactscan.net/tx/0xb594f8d4388c73b8e90b328cc3d47ad4058a1e8363e54e1e61d1a0a0af4ecdae) |
| 125 | expired | [`0xb594f8…`](https://lasna.reactscan.net/tx/0xb594f8d4388c73b8e90b328cc3d47ad4058a1e8363e54e1e61d1a0a0af4ecdae) | [`0xf47067…`](https://sepolia.basescan.org/tx/0xf47067fbad1c8912167a473421bbf298ccf0c590b17f6d03489a6cc704445444) | — | — | [`0x5735e0…`](https://lasna.reactscan.net/tx/0x5735e0fb3c94e0497bedbdbb3498eae9bf6c6449006af78ff98f289c04c2c6d3) |
| 126 | expired | [`0x5735e0…`](https://lasna.reactscan.net/tx/0x5735e0fb3c94e0497bedbdbb3498eae9bf6c6449006af78ff98f289c04c2c6d3) | [`0x91444a…`](https://sepolia.basescan.org/tx/0x91444a85174142f3707f9bc1765e172a0d3cb92aaa7879bff4edc9d4b111460e) | — | — | [`0xbf476b…`](https://lasna.reactscan.net/tx/0xbf476b400087aa8e69f75541e8eb3238e8a33b2e690323a2aa67e569741514a3) |
| 127 | expired | [`0xbf476b…`](https://lasna.reactscan.net/tx/0xbf476b400087aa8e69f75541e8eb3238e8a33b2e690323a2aa67e569741514a3) | [`0x682d5f…`](https://sepolia.basescan.org/tx/0x682d5fcd902bac87deed23bd751fc8448b01f518f6d2a8f60772489385c22771) | — | — | [`0xa26af3…`](https://lasna.reactscan.net/tx/0xa26af30035822a509801898be46b6e9b88eb781f6447ac6cc922bedd40e7fcdf) |
| 128 | expired | [`0xa26af3…`](https://lasna.reactscan.net/tx/0xa26af30035822a509801898be46b6e9b88eb781f6447ac6cc922bedd40e7fcdf) | [`0x360f07…`](https://sepolia.basescan.org/tx/0x360f077568a89952606257c7a19db5d216599b6616179b23c3aa4ceacd984f3a) | — | — | [`0xdea9b8…`](https://lasna.reactscan.net/tx/0xdea9b8cea9dd3b6825939ba891142d524350b78edfc6b08dbe5f079e426a1c65) |
| 129 | expired | [`0xdea9b8…`](https://lasna.reactscan.net/tx/0xdea9b8cea9dd3b6825939ba891142d524350b78edfc6b08dbe5f079e426a1c65) | [`0x9efe02…`](https://sepolia.basescan.org/tx/0x9efe02482b94150ea2d3abbcd7d4cd0ca7c63877102686fa3a6bcd8db3585700) | — | — | [`0x81c3e1…`](https://lasna.reactscan.net/tx/0x81c3e1d3eaa19f9ef48bd66826eba28489ddb0f00d6d29e36037bcfc49c28d5c) |
| 130 | expired | [`0x81c3e1…`](https://lasna.reactscan.net/tx/0x81c3e1d3eaa19f9ef48bd66826eba28489ddb0f00d6d29e36037bcfc49c28d5c) | [`0x110143…`](https://sepolia.basescan.org/tx/0x1101431c50391ed4e0bbd2835d804fcd5eb5fcfbff733a423700d422ca49cf62) | — | — | [`0x07318e…`](https://lasna.reactscan.net/tx/0x07318e45d32e2368c7e870acb022096d7c7301bee91b6a248c0f50a15ac90125) |
| 131 | expired | [`0x07318e…`](https://lasna.reactscan.net/tx/0x07318e45d32e2368c7e870acb022096d7c7301bee91b6a248c0f50a15ac90125) | [`0xd7326b…`](https://sepolia.basescan.org/tx/0xd7326bd104ff89a3a60c3e55fd754524708ec6f46c96f5d3e458a4452d220928) | — | — | [`0xc6f142…`](https://lasna.reactscan.net/tx/0xc6f142191f19ad6a92b7ddb1d5e3b284cf89ede0a4d49dc0741a2877118f590e) |
| 132 | expired | [`0xc6f142…`](https://lasna.reactscan.net/tx/0xc6f142191f19ad6a92b7ddb1d5e3b284cf89ede0a4d49dc0741a2877118f590e) | [`0x17adde…`](https://sepolia.basescan.org/tx/0x17adde375359d9e59b1f3e2cd9b4887cb16714429ab2e7c043fff7e905db7820) | — | — | [`0x3d06c6…`](https://lasna.reactscan.net/tx/0x3d06c6e72eb42d446a3ca1441f8905341735d2216dfe1aa0382b9e8fc8066c6b) |
| 133 | expired | [`0x3d06c6…`](https://lasna.reactscan.net/tx/0x3d06c6e72eb42d446a3ca1441f8905341735d2216dfe1aa0382b9e8fc8066c6b) | [`0x8301f7…`](https://sepolia.basescan.org/tx/0x8301f736d04bfffb19e29949bf04f82c03fa7e5a8574ec1c7002f370f6b544fa) | — | — | [`0xd5712f…`](https://lasna.reactscan.net/tx/0xd5712f1b06f5ace7880d3915ddca6f4d6eaf74ab35c6f4da1f84caaa4e457061) |
| 134 | expired | [`0xd5712f…`](https://lasna.reactscan.net/tx/0xd5712f1b06f5ace7880d3915ddca6f4d6eaf74ab35c6f4da1f84caaa4e457061) | [`0x4ad4d8…`](https://sepolia.basescan.org/tx/0x4ad4d8edff6a559bbddf67f029de998c31e63790b93b1d6c45a54f26ccba415b) | — | — | [`0x2ea221…`](https://lasna.reactscan.net/tx/0x2ea221cc80d84f221fa3bfec9311bd2512df6979a2e60b29853f18471e33398c) |
| 135 | no_trade | [`0x2ea221…`](https://lasna.reactscan.net/tx/0x2ea221cc80d84f221fa3bfec9311bd2512df6979a2e60b29853f18471e33398c) | [`0xc518cd…`](https://sepolia.basescan.org/tx/0xc518cd4b684865f7836236f9bf2e84240920cf1a13b6bb1b4fcd815ed4d233fb) | [`0x72deb4…`](https://sepolia.basescan.org/tx/0x72deb41966af262e801ecb9a16f78e4c1f838c703ca8250fea27053494c4b104) | [`0x3ba65a…`](https://lasna.reactscan.net/tx/0x3ba65a00db8136fa26ac8b705d9788965c92c8e33011ba1f2a0956ec546a7715) | [`0x3ba65a…`](https://lasna.reactscan.net/tx/0x3ba65a00db8136fa26ac8b705d9788965c92c8e33011ba1f2a0956ec546a7715) |
| 136 | no_trade | [`0x18f384…`](https://lasna.reactscan.net/tx/0x18f384db6006f1a37495748a7f0962133c77848beaa21885ac71272923952b61) | [`0x24c680…`](https://sepolia.basescan.org/tx/0x24c6809939ef7670ddf096de703f62e198c6b32923e3913987bb68e8c3be2549) | [`0xc9feb5…`](https://sepolia.basescan.org/tx/0xc9feb5e0914cb8254957e7560e402b7f38b176dcb9629b94302e82042324d7d1) | [`0x762b05…`](https://lasna.reactscan.net/tx/0x762b05d39022e5a2f88b0b053addec994f2cd1ccde0f3bc05aaf0c748e3fd7b3) | [`0x762b05…`](https://lasna.reactscan.net/tx/0x762b05d39022e5a2f88b0b053addec994f2cd1ccde0f3bc05aaf0c748e3fd7b3) |
| 137 | no_trade | [`0x119c8a…`](https://lasna.reactscan.net/tx/0x119c8a25cd55387174d1e4fc56aeb059d476c207c93b364e5bb2f8b33f5c8c8e) | [`0xaf021d…`](https://sepolia.basescan.org/tx/0xaf021d66c0b20ee6c6a264fd246bf376930279bbd73fa4d64b08b29399727c4c) | [`0x92eac7…`](https://sepolia.basescan.org/tx/0x92eac75b7b12f709ccb9797e3ba16e521b9be427b2a55f00e9965aa337b39742) | [`0x5acbcd…`](https://lasna.reactscan.net/tx/0x5acbcdc8d2bf5dcbf54f133e8d20eae16c952e1c38cd6ed4a6f582fa7d877cba) | [`0x5acbcd…`](https://lasna.reactscan.net/tx/0x5acbcdc8d2bf5dcbf54f133e8d20eae16c952e1c38cd6ed4a6f582fa7d877cba) |
| 138 | expired | [`0x053b75…`](https://lasna.reactscan.net/tx/0x053b754c8b6a9406f11714fd906add04e677c03f3510f2a3a41aa1e26e75e98c) | [`0xd2010f…`](https://sepolia.basescan.org/tx/0xd2010fb497a4913acf320aec3af41e766d938b93ac8b414f6643f82d11e1c730) | — | — | [`0x5118b7…`](https://lasna.reactscan.net/tx/0x5118b7bcae964bdb0f0016879df630e1180af70a1b723e4f890e102f19eb1f43) |
| 139 | expired | [`0x5118b7…`](https://lasna.reactscan.net/tx/0x5118b7bcae964bdb0f0016879df630e1180af70a1b723e4f890e102f19eb1f43) | [`0x318539…`](https://sepolia.basescan.org/tx/0x3185394e691abdd7a62d757f573679feff34d518d97dca16d7fade353a91dd2b) | — | — | [`0x16738c…`](https://lasna.reactscan.net/tx/0x16738c52803e9e8d9b1f8846e5925b06faba82f8f63099d95c7c9a7061ab5156) |
| 140 | expired | [`0x16738c…`](https://lasna.reactscan.net/tx/0x16738c52803e9e8d9b1f8846e5925b06faba82f8f63099d95c7c9a7061ab5156) | [`0x5295b8…`](https://sepolia.basescan.org/tx/0x5295b8e9da3077e009cf3cb73d3a16a208d1199ad0d03c6ae00bb1ffd91bfb09) | — | — | [`0x3b8d57…`](https://lasna.reactscan.net/tx/0x3b8d57b9ab6cd7f5f84d5f990aa3ec43add2bba8829af2f9a8c4f63743e8c361) |
| 141 | expired | [`0x3b8d57…`](https://lasna.reactscan.net/tx/0x3b8d57b9ab6cd7f5f84d5f990aa3ec43add2bba8829af2f9a8c4f63743e8c361) | [`0xde2893…`](https://sepolia.basescan.org/tx/0xde2893f2f28018a949eab99fde30fc3908e544e009c3422fe8f0f342e1d96acd) | — | — | [`0x3a4620…`](https://lasna.reactscan.net/tx/0x3a46205ceab6b555d144faaa51daac2ec8de024db68f6ef26f1857f7d69d6275) |
| 142 | expired | [`0x3a4620…`](https://lasna.reactscan.net/tx/0x3a46205ceab6b555d144faaa51daac2ec8de024db68f6ef26f1857f7d69d6275) | [`0xe8b197…`](https://sepolia.basescan.org/tx/0xe8b197448754983b7658243c29010881eb0be489efab55ad3a935458017c587f) | — | — | [`0x9b1ef0…`](https://lasna.reactscan.net/tx/0x9b1ef07851ddce0d0e2d8cc09648b124ae3f27cc9cd120ce09d0810faee445fb) |
| 143 | no_trade | [`0x9b1ef0…`](https://lasna.reactscan.net/tx/0x9b1ef07851ddce0d0e2d8cc09648b124ae3f27cc9cd120ce09d0810faee445fb) | [`0x2f3c62…`](https://sepolia.basescan.org/tx/0x2f3c62b517bbf2f41adddd520cdd01b18af38e8c68224acfe0e3c29a8fdf11b6) | [`0xe23bf0…`](https://sepolia.basescan.org/tx/0xe23bf01b77fc1a6ee6c1fddfb6981100e98d9b93eba5f019e2b6435fcae41f45) | [`0xfa76a3…`](https://lasna.reactscan.net/tx/0xfa76a344df6333692412c0fe0ba72988dd457a20673286df553019e5089b8323) | [`0xfa76a3…`](https://lasna.reactscan.net/tx/0xfa76a344df6333692412c0fe0ba72988dd457a20673286df553019e5089b8323) |
| 144 | no_trade | [`0x9ee604…`](https://lasna.reactscan.net/tx/0x9ee6040b354865f1c0609e2649d7a5138a5cf6a7ac830b75e3dce5506803df0e) | [`0x19db39…`](https://sepolia.basescan.org/tx/0x19db396219e56b3811d6b9b2354fee20f3fb057e3ca323bf4522d5c3f114894a) | [`0xb757cb…`](https://sepolia.basescan.org/tx/0xb757cbe55e7b12783750065f85f594e9e951c5f1c56e9a64dc2617c5705edf13) | [`0xb3146c…`](https://lasna.reactscan.net/tx/0xb3146c0d0a35203b5ab66e22e7ab3fe86c7d2eb4b99f67d9d5d75ab279cb1142) | [`0xb3146c…`](https://lasna.reactscan.net/tx/0xb3146c0d0a35203b5ab66e22e7ab3fe86c7d2eb4b99f67d9d5d75ab279cb1142) |
| 145 | no_trade | [`0x652fc9…`](https://lasna.reactscan.net/tx/0x652fc9d12b54c9db045a6093746ce01f45bc59dff8004d82584b0945bab2dce7) | [`0xd6b1a6…`](https://sepolia.basescan.org/tx/0xd6b1a6afcb5b90701441d0a03c12cbb93cd96dd7a99c347c47878e21dfc96e45) | [`0x05b05f…`](https://sepolia.basescan.org/tx/0x05b05fa00e66fef7a97c3d7aa5b6d7921ab949010692d626d23b29362b55b8d9) | [`0x01b3d1…`](https://lasna.reactscan.net/tx/0x01b3d18a0668b46d405a0627b4be9f6b19bc5402fba98cfa002bde51fa1649ef) | [`0x01b3d1…`](https://lasna.reactscan.net/tx/0x01b3d18a0668b46d405a0627b4be9f6b19bc5402fba98cfa002bde51fa1649ef) |
| 146 | no_trade | [`0xbb1936…`](https://lasna.reactscan.net/tx/0xbb1936d7816b76cd36e2fe1bb8cddc09490d891ab3a7a76441d32e4ba457959a) | [`0xee2476…`](https://sepolia.basescan.org/tx/0xee247665b926e15a61a6482f5ed81e9347b400621f730f95d025c3d2e1af1067) | [`0xd69eb1…`](https://sepolia.basescan.org/tx/0xd69eb1a6ca2fe78275ca6a88391f049e2193495883c1ffb8478758d7a89cd6cd) | [`0xbae045…`](https://lasna.reactscan.net/tx/0xbae045903363842bfd627ce039166b3a4677c77131d597d9322321add2d61d79) | [`0xbae045…`](https://lasna.reactscan.net/tx/0xbae045903363842bfd627ce039166b3a4677c77131d597d9322321add2d61d79) |
| 147 | no_trade | [`0x93aaf6…`](https://lasna.reactscan.net/tx/0x93aaf6c1935a864c4396832c2dc76d4e4adeccbedfe26d6fdd280691f86ae74b) | [`0x73565b…`](https://sepolia.basescan.org/tx/0x73565b1779b748f24fc5ee5236bdd74d094e8f877c0d83d58b962a7df73827f4) | [`0xb30d85…`](https://sepolia.basescan.org/tx/0xb30d858a7ca6ea03f5715698510467a1696f8fed8ddbbd246eba52c9194a3c09) | [`0xc46c7e…`](https://lasna.reactscan.net/tx/0xc46c7e7a630c65eb2601bb79495a66970ed8745509ac98ea67cddd2d49f885d6) | [`0xc46c7e…`](https://lasna.reactscan.net/tx/0xc46c7e7a630c65eb2601bb79495a66970ed8745509ac98ea67cddd2d49f885d6) |
| 148 | no_trade | [`0x405c64…`](https://lasna.reactscan.net/tx/0x405c64f369d630879ed994123393fb0f156481969a7a86e1361ec509e53fc3bf) | [`0x52ba6a…`](https://sepolia.basescan.org/tx/0x52ba6a8a88064d3ee10a09755ac3ed7028e3fdffc86b1d3dcd3ea2f02a10da70) | [`0xa75684…`](https://sepolia.basescan.org/tx/0xa75684acd104ff5aff4d4109ea11cdee047bd53dbd28d5c1215c5e29c167c147) | [`0x473568…`](https://lasna.reactscan.net/tx/0x473568ad1d35ca2d11f6e9827e229b0824c1ec4c7e774900440ae5638984ca95) | [`0x473568…`](https://lasna.reactscan.net/tx/0x473568ad1d35ca2d11f6e9827e229b0824c1ec4c7e774900440ae5638984ca95) |
| 149 | no_trade | [`0x2d0f75…`](https://lasna.reactscan.net/tx/0x2d0f756ccdfd0b89163957f1ee5f0ef542cbcbed7c6f1421d4c32a31694a085b) | [`0xf4e083…`](https://sepolia.basescan.org/tx/0xf4e083123b17fc6f482a57d5b7e073dcd0591cf7c8abc11d82e685f85f423b14) | [`0x4bf6e8…`](https://sepolia.basescan.org/tx/0x4bf6e87c7ce704acd5607ddfe285cbbbffe4d3f04f59888a35d4720ae6fc8bf9) | [`0xfdc402…`](https://lasna.reactscan.net/tx/0xfdc402482333dda9ef2c2980df14c84178f37f5c4c2386d06085b6bca1a4cbe5) | [`0xfdc402…`](https://lasna.reactscan.net/tx/0xfdc402482333dda9ef2c2980df14c84178f37f5c4c2386d06085b6bca1a4cbe5) |
| 150 | no_trade | [`0x8457a1…`](https://lasna.reactscan.net/tx/0x8457a16aa3a3402a4ac152b4577f72cb984faecd3ae56af6f8583fb6915bac2e) | [`0x12a7f9…`](https://sepolia.basescan.org/tx/0x12a7f9c6e5912953898b20cf2667c08903fa0d5c100eaf478fd318fcfedccd83) | [`0x74f655…`](https://sepolia.basescan.org/tx/0x74f6553bbff8be1c675e6718c10e850fd8d68e2786364d3343a1c6b8d9159e94) | [`0xc074b5…`](https://lasna.reactscan.net/tx/0xc074b59a5433657386ad38fab7128477e73e00e89fa57283b7b4f324cb540417) | [`0xc074b5…`](https://lasna.reactscan.net/tx/0xc074b59a5433657386ad38fab7128477e73e00e89fa57283b7b4f324cb540417) |
| 151 | no_trade | [`0x77628f…`](https://lasna.reactscan.net/tx/0x77628fee857d5fb6468e04d78f794d2762d3285e184e7987c2f34c9bfc3da45c) | [`0x0715e0…`](https://sepolia.basescan.org/tx/0x0715e02894ae110d6dce010f96e6e9b88494afb3cc16b6decc46a436c7608a29) | [`0x95239c…`](https://sepolia.basescan.org/tx/0x95239c8ca084776b90fd93de1696dcc843796a987075c7a999b591d143787991) | [`0x644fe1…`](https://lasna.reactscan.net/tx/0x644fe1efb3eff3e17acd3b565a9ceadc9185b906effc488eac9c79651e500fe9) | [`0x644fe1…`](https://lasna.reactscan.net/tx/0x644fe1efb3eff3e17acd3b565a9ceadc9185b906effc488eac9c79651e500fe9) |
| 152 | no_trade | [`0xcc4961…`](https://lasna.reactscan.net/tx/0xcc496127b12a51cd7358b4a4d2c3dd5e7f2468e89f00499d611eb5a1c178ca6b) | [`0x07cd0f…`](https://sepolia.basescan.org/tx/0x07cd0f180c2585631cfb05baa1a910d463eb6f450e282968fc64af20f612805c) | [`0x341082…`](https://sepolia.basescan.org/tx/0x3410820742e4f23992f4c5c05b8e507a7d8fac4d7ca94afa43b59cd8c7278f2d) | [`0x8d52b1…`](https://lasna.reactscan.net/tx/0x8d52b12d771b2c69a0b1d4ac62fb2cddddf7307ec02d20a4fb0526093661363d) | [`0x8d52b1…`](https://lasna.reactscan.net/tx/0x8d52b12d771b2c69a0b1d4ac62fb2cddddf7307ec02d20a4fb0526093661363d) |
| 153 | no_trade | [`0x1f3aaf…`](https://lasna.reactscan.net/tx/0x1f3aafb069ee8d314630a25004e6ac4bdf7c86cbf58cdf33d467cf7b8ed9fb0d) | [`0xa3fc72…`](https://sepolia.basescan.org/tx/0xa3fc727de60e53ecf66bf1538c41dc48a58d03f419c562f37155ca90c22a5dba) | [`0xc202eb…`](https://sepolia.basescan.org/tx/0xc202ebe4e173b26406c7d1dfc2cfc9384ae8c72aeb348616a71817889c8111e7) | [`0x60263c…`](https://lasna.reactscan.net/tx/0x60263c7c4ecfdfb4861fce685e8e8a6679a363216b3a66ed3efe29fbb6c0c73e) | [`0x60263c…`](https://lasna.reactscan.net/tx/0x60263c7c4ecfdfb4861fce685e8e8a6679a363216b3a66ed3efe29fbb6c0c73e) |
| 154 | no_trade | [`0x6ba6cf…`](https://lasna.reactscan.net/tx/0x6ba6cf27936044766c6ed36f7b5e785e4f3ecbb29455951dbcffcad9eae30f87) | [`0xf02d3b…`](https://sepolia.basescan.org/tx/0xf02d3b766918ddca8bf4e9278fae50b5f05282ec6534c460ee7b04f9865bae8a) | [`0x5bb739…`](https://sepolia.basescan.org/tx/0x5bb73900524509a2ad3a0a2c02c44008546370c4f040bcdb78ff9b72f60123bd) | [`0x577642…`](https://lasna.reactscan.net/tx/0x577642965643f82aa1d41913451738bafe68328342a01713f643ed74f4d0ea5b) | [`0x577642…`](https://lasna.reactscan.net/tx/0x577642965643f82aa1d41913451738bafe68328342a01713f643ed74f4d0ea5b) |
| 155 | no_trade | [`0xa7cbfd…`](https://lasna.reactscan.net/tx/0xa7cbfd7abdfe960c3a0f5e0eaec2c192e38d196a2d8860025f4af2483cdd438f) | [`0x029f4d…`](https://sepolia.basescan.org/tx/0x029f4dfed9e10db0aeee81023f0cfc645bf1847c2564b7a009a7f0a5ab17bbd7) | [`0xdad3f3…`](https://sepolia.basescan.org/tx/0xdad3f34a6d8528bd42f3fe5821e39de590e12338ba2430d7d04c1b4c86c9a4eb) | [`0xd0fbbe…`](https://lasna.reactscan.net/tx/0xd0fbbe6b97e9d96257e9501f9b2c82b46e78fdc540a887b2f4ae954c83c0377b) | [`0xd0fbbe…`](https://lasna.reactscan.net/tx/0xd0fbbe6b97e9d96257e9501f9b2c82b46e78fdc540a887b2f4ae954c83c0377b) |
| 156 | no_trade | [`0xf60f81…`](https://lasna.reactscan.net/tx/0xf60f81a9b029a7309f9e9aefff1b452b9d05b823e785649527270c3db35c9d87) | [`0x30c812…`](https://sepolia.basescan.org/tx/0x30c812b8825c726bca42b6bde85af3c864c810333010e16df66279320c666708) | [`0x255f41…`](https://sepolia.basescan.org/tx/0x255f410dc9024a57c4e29b6f5cfaf2faaeed47f89ed8acd9945ab2ce1e05184c) | [`0xf5e040…`](https://lasna.reactscan.net/tx/0xf5e040688bc1717cb443fa5c42985a1da0ed372d43bca5b3d6be6878b37f3e8f) | [`0xf5e040…`](https://lasna.reactscan.net/tx/0xf5e040688bc1717cb443fa5c42985a1da0ed372d43bca5b3d6be6878b37f3e8f) |
| 157 | expired | [`0x444c16…`](https://lasna.reactscan.net/tx/0x444c16612504a35ff8754c83e51e7c945d50564a17c3c18abeac63cd50e5a4c9) | [`0x29d181…`](https://sepolia.basescan.org/tx/0x29d18139d158aed0ed71e0f117c5475300dbf2a293161edc706a090631b0f6a2) | — | — | [`0x48892c…`](https://lasna.reactscan.net/tx/0x48892ca06523042546d7d32210d4612f372975d18d4670ec09499a624603fcf5) |
| 158 | expired | [`0x48892c…`](https://lasna.reactscan.net/tx/0x48892ca06523042546d7d32210d4612f372975d18d4670ec09499a624603fcf5) | [`0x1d05cc…`](https://sepolia.basescan.org/tx/0x1d05ccb169f7fc92dfb2f49d8eca73ea42bdec0d2d8a86eeb9fd27082b1e6df2) | — | — | [`0x195966…`](https://lasna.reactscan.net/tx/0x1959668f0d2d5be714f42d3b748eb36cbba728a4a66faf149101f05f2f97d4bd) |
| 159 | expired | [`0x195966…`](https://lasna.reactscan.net/tx/0x1959668f0d2d5be714f42d3b748eb36cbba728a4a66faf149101f05f2f97d4bd) | [`0xf42d31…`](https://sepolia.basescan.org/tx/0xf42d316771e7b0c4bd5f7fa0e0e88295e356da6ec7024dca351572671097bf47) | — | — | [`0x8f12ac…`](https://lasna.reactscan.net/tx/0x8f12acddef130a9b2bddcae5d12900cc5811b5377285b842861f0e1b1386d095) |
| 160 | rejected | [`0x8f12ac…`](https://lasna.reactscan.net/tx/0x8f12acddef130a9b2bddcae5d12900cc5811b5377285b842861f0e1b1386d095) | [`0x6d0e20…`](https://sepolia.basescan.org/tx/0x6d0e20468d7dfbd076d4379f19a0e86b06335e05985d477d9ed0d5b6479269df) | [`0xe06e4f…`](https://sepolia.basescan.org/tx/0xe06e4f1cd8c58763b1a0ed938636ba59accf5ca871dd408f61251dacf1968e95) | [`0x6fe3c8…`](https://lasna.reactscan.net/tx/0x6fe3c868b3f278d513a837936c6fb51506b4119321706eb42ad75eadc1c98dba) | [`0x6fe3c8…`](https://lasna.reactscan.net/tx/0x6fe3c868b3f278d513a837936c6fb51506b4119321706eb42ad75eadc1c98dba) · [`0xc95956…`](https://lasna.reactscan.net/tx/0xc959563befb8763d805e3f32db3ba024315b2210d70cb3558d2f9c10eed48d3f) |
| 161 | expired | [`0xc95956…`](https://lasna.reactscan.net/tx/0xc959563befb8763d805e3f32db3ba024315b2210d70cb3558d2f9c10eed48d3f) | [`0xcd540f…`](https://sepolia.basescan.org/tx/0xcd540f6c4de9764a421b386affb0e035ca20098fc9a18bbff159ac6e1a53491b) | — | — | [`0x0da11c…`](https://lasna.reactscan.net/tx/0x0da11cf648174b7327ba671502aecd3e9f03759677b129a7b50f52f2c7a5a4d9) |
| 162 | expired | [`0x0da11c…`](https://lasna.reactscan.net/tx/0x0da11cf648174b7327ba671502aecd3e9f03759677b129a7b50f52f2c7a5a4d9) | [`0xde054e…`](https://sepolia.basescan.org/tx/0xde054ee93311db3a7818de778f21fda9467dfda680eb3d783977065acf7a6496) | — | — | [`0x97336d…`](https://lasna.reactscan.net/tx/0x97336dc0f4303c132f67da147fa2640ab84e4e8055e05fb6dae55815bbbef5d6) |
| 163 | expired | [`0x97336d…`](https://lasna.reactscan.net/tx/0x97336dc0f4303c132f67da147fa2640ab84e4e8055e05fb6dae55815bbbef5d6) | [`0x0cd31a…`](https://sepolia.basescan.org/tx/0x0cd31a225f458dd88e3bd674b87ae563502ec0255fb17fe78b52b6de9f367655) | — | — | [`0x925251…`](https://lasna.reactscan.net/tx/0x92525175209eb28a0f42fce5ed8afff8f1f182584c1b91ffbd09de555e74b431) |
| 164 | expired | [`0x925251…`](https://lasna.reactscan.net/tx/0x92525175209eb28a0f42fce5ed8afff8f1f182584c1b91ffbd09de555e74b431) | [`0x71a439…`](https://sepolia.basescan.org/tx/0x71a43935b3354295cc487a657c9a295ff9f7033264e202af05aeef6bdf0e34c9) | — | — | [`0xb6da4d…`](https://lasna.reactscan.net/tx/0xb6da4d26f30eb40e7cb376f225b58ca3c2814761ef1b7d95eda665168878abb6) |
| 165 | expired | [`0xb6da4d…`](https://lasna.reactscan.net/tx/0xb6da4d26f30eb40e7cb376f225b58ca3c2814761ef1b7d95eda665168878abb6) | [`0x0b4848…`](https://sepolia.basescan.org/tx/0x0b4848efffcb8d058f32bab659993d13a42af212f2f748388653935c973dca24) | — | — | [`0x51b360…`](https://lasna.reactscan.net/tx/0x51b3600155c6a02e9e9fa6f3caf96b20dd8f481a775d06f9f4e532a821cab0ad) |
| 166 | expired | [`0x51b360…`](https://lasna.reactscan.net/tx/0x51b3600155c6a02e9e9fa6f3caf96b20dd8f481a775d06f9f4e532a821cab0ad) | [`0x9a55b2…`](https://sepolia.basescan.org/tx/0x9a55b26314227bace090766ea823b3989c9a15c9849af45366425c402564a093) | — | — | [`0x78ce1d…`](https://lasna.reactscan.net/tx/0x78ce1df8784f38f094406956dd37a5e25422f48b56062de50a78af9f17692820) |
| 167 | expired | [`0x78ce1d…`](https://lasna.reactscan.net/tx/0x78ce1df8784f38f094406956dd37a5e25422f48b56062de50a78af9f17692820) | [`0x07bf6b…`](https://sepolia.basescan.org/tx/0x07bf6b92ba6642e41e15d249afc9f4e9cefcdc2d98cc33919d2d1fd9c8d2215b) | — | — | [`0x2112ac…`](https://lasna.reactscan.net/tx/0x2112acd4ad9525c023f6639ce8f8751331cc51c62df4c9d32a57b62c4cc5c6bc) |
| 168 | expired | [`0x2112ac…`](https://lasna.reactscan.net/tx/0x2112acd4ad9525c023f6639ce8f8751331cc51c62df4c9d32a57b62c4cc5c6bc) | [`0xae5ea3…`](https://sepolia.basescan.org/tx/0xae5ea399570509edbf9373e36d46dc2715eb45c51633d2a6eab3b72b4c189aea) | — | — | [`0x3ae7e7…`](https://lasna.reactscan.net/tx/0x3ae7e7b8fd9aa7ddeba7ececc5990c027d7e9327059b220bc6ef10729274b7e5) |
| 169 | expired | [`0x3ae7e7…`](https://lasna.reactscan.net/tx/0x3ae7e7b8fd9aa7ddeba7ececc5990c027d7e9327059b220bc6ef10729274b7e5) | [`0x2a51f8…`](https://sepolia.basescan.org/tx/0x2a51f829101036b68c18ce98ae441ec535e752b9a8ba7c7c016d46b373b39db0) | — | — | [`0x5f4a61…`](https://lasna.reactscan.net/tx/0x5f4a61019e8727770060402f9b94fd71f11250bc21b6bbc85dffd90348734467) |
| 170 | expired | [`0x5f4a61…`](https://lasna.reactscan.net/tx/0x5f4a61019e8727770060402f9b94fd71f11250bc21b6bbc85dffd90348734467) | [`0xabb739…`](https://sepolia.basescan.org/tx/0xabb739631f3f044eaac2f254264b10fec500e8521fa01aa47d8d63fb73f63436) | — | — | [`0x5df5c7…`](https://lasna.reactscan.net/tx/0x5df5c7bdde2848d54531990c186a1e9c935758a98d4844fcf68c48b55e843bae) |
| 171 | expired | [`0x5df5c7…`](https://lasna.reactscan.net/tx/0x5df5c7bdde2848d54531990c186a1e9c935758a98d4844fcf68c48b55e843bae) | [`0xc28886…`](https://sepolia.basescan.org/tx/0xc28886755f2034cf64e484f8c3e2bbd32bd4b2a2f54b3f130dad3ab17e25e771) | — | — | [`0x217614…`](https://lasna.reactscan.net/tx/0x217614123d06730315c1ea525a085c638249af48d2a73d732bd1c311ce34e0ba) |
| 172 | expired | [`0x217614…`](https://lasna.reactscan.net/tx/0x217614123d06730315c1ea525a085c638249af48d2a73d732bd1c311ce34e0ba) | [`0x71efc1…`](https://sepolia.basescan.org/tx/0x71efc19da4e83fd3c512dc1fac2fd89285e13886a333f2c9534627ce223cd992) | — | — | [`0x1e984d…`](https://lasna.reactscan.net/tx/0x1e984de3154187e2934429b05611b8804754c82aa48357af824646ae2feb2c7d) |
| 173 | expired | [`0x1e984d…`](https://lasna.reactscan.net/tx/0x1e984de3154187e2934429b05611b8804754c82aa48357af824646ae2feb2c7d) | [`0x1fd8ea…`](https://sepolia.basescan.org/tx/0x1fd8ea79cac9121fabadd1fa0b3f391036d72980c103375568ab267f9dc7b043) | — | — | [`0x279731…`](https://lasna.reactscan.net/tx/0x2797312f111d1c97e2521cd6aca1404ad4553bae115cfccf8c7461fbf822f5e2) |
| 174 | expired | [`0x279731…`](https://lasna.reactscan.net/tx/0x2797312f111d1c97e2521cd6aca1404ad4553bae115cfccf8c7461fbf822f5e2) | [`0x864d24…`](https://sepolia.basescan.org/tx/0x864d249e61c10c6b2afd5f7b90fc1cb68e1099dca059612f937522a66a84fec9) | — | — | [`0x58ff77…`](https://lasna.reactscan.net/tx/0x58ff773946e281639ce448c54ab48738429e1ddb79e2100ffb04df682e305af8) |
| 175 | expired | [`0x58ff77…`](https://lasna.reactscan.net/tx/0x58ff773946e281639ce448c54ab48738429e1ddb79e2100ffb04df682e305af8) | [`0x3d6261…`](https://sepolia.basescan.org/tx/0x3d626112d906c4423ec9795318d75d3ed4c8a0c7c0645b165763e1b67c39f46a) | — | — | [`0x2e6450…`](https://lasna.reactscan.net/tx/0x2e645005d72d8f388d1423f20b808756b7c2904bbba4642aa469ecc3352de0f2) |
| 176 | expired | [`0x2e6450…`](https://lasna.reactscan.net/tx/0x2e645005d72d8f388d1423f20b808756b7c2904bbba4642aa469ecc3352de0f2) | [`0xcd15f3…`](https://sepolia.basescan.org/tx/0xcd15f3c05e5ec5caea37bbd4e4ba020a87713217c5d529761bf71107d4c1606f) | — | — | [`0x54420f…`](https://lasna.reactscan.net/tx/0x54420fe9eed12d0d63b95e1c50795a6e7466ae92a261d71166ecb6640d5845d3) |
| 177 | expired | [`0x54420f…`](https://lasna.reactscan.net/tx/0x54420fe9eed12d0d63b95e1c50795a6e7466ae92a261d71166ecb6640d5845d3) | [`0x47d7c8…`](https://sepolia.basescan.org/tx/0x47d7c8ab385e45aa8e60a8e596e7e9252cbf6bc8acb2a727996748c4cf7b63cd) | — | — | [`0x403e6d…`](https://lasna.reactscan.net/tx/0x403e6dd3dc12045e9fd78b3042a4162b87a97c58d4facf5d6c75263a90d94c6a) |
| 178 | rejected | [`0x403e6d…`](https://lasna.reactscan.net/tx/0x403e6dd3dc12045e9fd78b3042a4162b87a97c58d4facf5d6c75263a90d94c6a) | [`0xfabc14…`](https://sepolia.basescan.org/tx/0xfabc141397d510a3e354eedd29ae8ddddc4c458b7f2e71ab39da0a27ca5c5435) | [`0x389452…`](https://sepolia.basescan.org/tx/0x38945245dc4cdc8667f8020ebae05b163c1501f9018b469fd7ecc757bbb4a379) | [`0xe53bb5…`](https://lasna.reactscan.net/tx/0xe53bb5a20ea22e6e4194bdc9ab544d69236ad1f7781c4f700acc8f6de92df6d7) | [`0xe53bb5…`](https://lasna.reactscan.net/tx/0xe53bb5a20ea22e6e4194bdc9ab544d69236ad1f7781c4f700acc8f6de92df6d7) · [`0x962262…`](https://lasna.reactscan.net/tx/0x962262697e4d90cc9669d749037b9d0d98084d151de13e2b2f162e693b901dae) |
| 179 | no_trade | [`0x962262…`](https://lasna.reactscan.net/tx/0x962262697e4d90cc9669d749037b9d0d98084d151de13e2b2f162e693b901dae) | [`0xdb76a2…`](https://sepolia.basescan.org/tx/0xdb76a2bf5432c483a03c9be7a3401e5b0521d57baedb8fbca306a7d3c1d3ea83) | [`0x5a27c1…`](https://sepolia.basescan.org/tx/0x5a27c15c637578e1c4f501f883635f78a3b8afe69654fb8764984eaf65605162) | [`0x0823dd…`](https://lasna.reactscan.net/tx/0x0823dd43003e5aef2cb034c0811d72d1f5bbc78ed57e6bca570d1a75aa4fb649) | [`0x0823dd…`](https://lasna.reactscan.net/tx/0x0823dd43003e5aef2cb034c0811d72d1f5bbc78ed57e6bca570d1a75aa4fb649) |
| 180 | no_trade | [`0x514de7…`](https://lasna.reactscan.net/tx/0x514de7a873d7dca7fe58c5590bb8e38b06632753300fde8e34c174e02663314a) | [`0xb24655…`](https://sepolia.basescan.org/tx/0xb2465520a18706a7f6cc7a9caa9eae651e008c310106951a48fceb49626533cb) | [`0xde89b8…`](https://sepolia.basescan.org/tx/0xde89b800e92eab410b75f511b3c0a6a3f044345353957a7d21ff5c5ecb739d3a) | [`0x36b5f1…`](https://lasna.reactscan.net/tx/0x36b5f19ad18757c09294be5ae4d6dfffd5a097d7322dcff30ff5daf1f9e96542) | [`0x36b5f1…`](https://lasna.reactscan.net/tx/0x36b5f19ad18757c09294be5ae4d6dfffd5a097d7322dcff30ff5daf1f9e96542) |
| 181 | no_trade | [`0x4c44aa…`](https://lasna.reactscan.net/tx/0x4c44aafb9d5a61a0d3763bbc32ef66da5cf59a91e60eae0c134d9a8813cbacd0) | [`0x1b33d7…`](https://sepolia.basescan.org/tx/0x1b33d709943bbf76dfdfb757ec9bc0c061e4ebc6330b2dd5e4f03a4e1844c658) | [`0xed4e5a…`](https://sepolia.basescan.org/tx/0xed4e5aa2f979e5ad52c44cc09f553f84959b71ab64145e34499f73fc59fd937a) | [`0x52d4a6…`](https://lasna.reactscan.net/tx/0x52d4a66865cf12258ac58bf3f60e53caf040f2ed69ee9e28424cdb195f6a9f7f) | [`0x52d4a6…`](https://lasna.reactscan.net/tx/0x52d4a66865cf12258ac58bf3f60e53caf040f2ed69ee9e28424cdb195f6a9f7f) |
| 182 | no_trade | [`0xe4dc44…`](https://lasna.reactscan.net/tx/0xe4dc44bbcf24309c17fea505da705ecb3d66da64fb4835b5c73ed14990888ec1) | [`0xebd307…`](https://sepolia.basescan.org/tx/0xebd3073e41105a35461d18f847a689ce75e8143939fd2b656a2c92dd11139924) | [`0xa4ee23…`](https://sepolia.basescan.org/tx/0xa4ee23a90f6bfdc765558115554e0b36e30ab8a17819041be3fe2c38e05de29a) | [`0x5155b0…`](https://lasna.reactscan.net/tx/0x5155b05647968c03b8751f7364608b0327e753c8d96572820f9dc1dae409b8c4) | [`0x5155b0…`](https://lasna.reactscan.net/tx/0x5155b05647968c03b8751f7364608b0327e753c8d96572820f9dc1dae409b8c4) |
| 183 | no_trade | [`0x568c96…`](https://lasna.reactscan.net/tx/0x568c96d0dcfc10a0aea4101cb1b46c47d96d7a86a9ef7d3953121391fd14b996) | [`0x4bd535…`](https://sepolia.basescan.org/tx/0x4bd53577a012fdc4560fa2b4849f85070c4cac44d70f57b58efacb62ddf7e462) | [`0x1b9b20…`](https://sepolia.basescan.org/tx/0x1b9b203dfe0af6b34f3eb5fdd6e561f286f169544dbf45d6d4f754232502ff44) | [`0x9c48ec…`](https://lasna.reactscan.net/tx/0x9c48ec2ea28b32cd1bb7b0981dee82981baec31d7f53967ddded7577002f1e69) | [`0x9c48ec…`](https://lasna.reactscan.net/tx/0x9c48ec2ea28b32cd1bb7b0981dee82981baec31d7f53967ddded7577002f1e69) |
| 184 | no_trade | [`0x7bf0a3…`](https://lasna.reactscan.net/tx/0x7bf0a3a328fb4b9fb787ea987c0228f22df63c3e1829735660d0b67e9226dbd2) | [`0x9b7b95…`](https://sepolia.basescan.org/tx/0x9b7b952611598085e6be81bc8b3ebf94789757e8246757bda152e06678cb8838) | [`0xb823e3…`](https://sepolia.basescan.org/tx/0xb823e35f2c1fcd3e068c3dfc33846b206700d2c7373fee67d190f69ab68158a0) | [`0x596781…`](https://lasna.reactscan.net/tx/0x596781d911b6638b42618e97ac73c19cdff97bfdcb9209252e7445a2e7850cc6) | [`0x596781…`](https://lasna.reactscan.net/tx/0x596781d911b6638b42618e97ac73c19cdff97bfdcb9209252e7445a2e7850cc6) |
| 185 | no_trade | [`0x4efc93…`](https://lasna.reactscan.net/tx/0x4efc93932789361e0ece506717bcf2788cb9db616e0b184e6bbf789f854a0efc) | [`0xc57773…`](https://sepolia.basescan.org/tx/0xc577732e42a49cd0bb32327f6d6f1554399a603f3cc20ff24cdc29672ba6e988) | [`0x48bb1c…`](https://sepolia.basescan.org/tx/0x48bb1c0015829273b82d64b8a55556add256817870cc4b903ec925f658d9d638) | [`0x47d6b6…`](https://lasna.reactscan.net/tx/0x47d6b6a3b64a900ae9ac792d824bd3480f8abbcd2fb20641b9c1f260b90359bc) | [`0x47d6b6…`](https://lasna.reactscan.net/tx/0x47d6b6a3b64a900ae9ac792d824bd3480f8abbcd2fb20641b9c1f260b90359bc) |
| 186 | expired | [`0x7b6dc5…`](https://lasna.reactscan.net/tx/0x7b6dc520b6c31d8ca26ae2f7aca74c39367b3ab3cdb28031ba2cd91aed5b6f81) | [`0x96d991…`](https://sepolia.basescan.org/tx/0x96d9912a8e8dec25b30992cf4e6d70e669c73195bbd2f4e61e40bfc8aaa66561) | — | — | [`0x524e0e…`](https://lasna.reactscan.net/tx/0x524e0edfdee3e414011df332b9e4f61c5e268398207ebf744e9806c6190e8460) |
| 187 | expired | [`0x524e0e…`](https://lasna.reactscan.net/tx/0x524e0edfdee3e414011df332b9e4f61c5e268398207ebf744e9806c6190e8460) | [`0xae8230…`](https://sepolia.basescan.org/tx/0xae82309d675d11ffa8832f41e03eef386a514386d351a6d2acb20b13c61d46cb) | — | — | [`0x342d56…`](https://lasna.reactscan.net/tx/0x342d563b8b0a7209cc794f12ed93b9f592f35cbfd86b9f14054515a5a1ec70c8) |
| 188 | expired | [`0x342d56…`](https://lasna.reactscan.net/tx/0x342d563b8b0a7209cc794f12ed93b9f592f35cbfd86b9f14054515a5a1ec70c8) | [`0x796dc6…`](https://sepolia.basescan.org/tx/0x796dc60287f8eb8a1564b2b1d682348b261ec7b3dff78dade4a016492003f880) | — | — | [`0x6f9a33…`](https://lasna.reactscan.net/tx/0x6f9a339bc68a3923fd94ea041a05de10cb2b71ca7e4330fc8d486d65b5d69b2a) |
| 189 | expired | [`0x6f9a33…`](https://lasna.reactscan.net/tx/0x6f9a339bc68a3923fd94ea041a05de10cb2b71ca7e4330fc8d486d65b5d69b2a) | [`0xcb6071…`](https://sepolia.basescan.org/tx/0xcb607153d03884a5ac54090d2c894712a2c9c25397522aaacfe50bb801f9e1e6) | — | — | [`0x486e1a…`](https://lasna.reactscan.net/tx/0x486e1ab7ae86d2c7a5baa6bc1b1e216fdd57977a5e267bbd54de68e7a1932649) |
| 190 | expired | [`0x486e1a…`](https://lasna.reactscan.net/tx/0x486e1ab7ae86d2c7a5baa6bc1b1e216fdd57977a5e267bbd54de68e7a1932649) | [`0x49e936…`](https://sepolia.basescan.org/tx/0x49e9368cc5b8cc0f2c7084f52acd8cd3b6ce9348aad14b65496633ca90af60e9) | — | — | [`0xd031a1…`](https://lasna.reactscan.net/tx/0xd031a1cd924e0a683782b04a008f816af752a011ba922ae0c3d29fb6edacc6b6) |
| 191 | no_trade | [`0xd031a1…`](https://lasna.reactscan.net/tx/0xd031a1cd924e0a683782b04a008f816af752a011ba922ae0c3d29fb6edacc6b6) | [`0x7c5e40…`](https://sepolia.basescan.org/tx/0x7c5e40c4e130af3681dd94ebeb6cad82dc52c3dd6fe63a1bcdebd3b690e826fb) | [`0xf28f31…`](https://sepolia.basescan.org/tx/0xf28f3156f63f75fe82c575e4235dfdc1e465657fe102c80f00cb8d8436804072) | [`0x7387f7…`](https://lasna.reactscan.net/tx/0x7387f75b64c0f06b911d57ede15bca5dd92f0c61d8c82a8272d2a6d5bfdafd79) | [`0x7387f7…`](https://lasna.reactscan.net/tx/0x7387f75b64c0f06b911d57ede15bca5dd92f0c61d8c82a8272d2a6d5bfdafd79) |
| 192 | no_trade | [`0xffc923…`](https://lasna.reactscan.net/tx/0xffc9232d1c4f7c3794889b6c1cc3bdc7b77b09788b882ed8facab2ce1e69525f) | [`0x1b5fba…`](https://sepolia.basescan.org/tx/0x1b5fba63939651538eeaf07445f094f04ab1ef56097a292b6c2611e9b75f15b8) | [`0x39d177…`](https://sepolia.basescan.org/tx/0x39d1779130a58ffb10b721898aee66f744e72a28f2b31fca3d6793867ecb0018) | [`0x780d6c…`](https://lasna.reactscan.net/tx/0x780d6cefaae67c04321631ae7a0d2f9c6c7fa68af15eeb2d3ac4436ba7a1f7a3) | [`0x780d6c…`](https://lasna.reactscan.net/tx/0x780d6cefaae67c04321631ae7a0d2f9c6c7fa68af15eeb2d3ac4436ba7a1f7a3) |
| 193 | no_trade | [`0xb8bda2…`](https://lasna.reactscan.net/tx/0xb8bda275ae557c1e4a4d459647141d8e15850904cf5e203676cc60f398edb411) | [`0x80d6c2…`](https://sepolia.basescan.org/tx/0x80d6c29993ff2ea295929a8b7bd452f3d867d6edacf6751941ff25f07f0e9e23) | [`0x09978f…`](https://sepolia.basescan.org/tx/0x09978fbe4a4a1751279e11c33690d5ef369a2e6ce0709735de5cab38360b6358) | [`0xb84856…`](https://lasna.reactscan.net/tx/0xb848561a0784a42a4af099f4909f3a212e44303562ce6ba93fff5b0f382f9fe1) | [`0xb84856…`](https://lasna.reactscan.net/tx/0xb848561a0784a42a4af099f4909f3a212e44303562ce6ba93fff5b0f382f9fe1) |
| 194 | no_trade | [`0x4be437…`](https://lasna.reactscan.net/tx/0x4be437656ae2c3b8ab79e23050788cbe9579aa42d8ae26648aac59b16d8d440e) | [`0x7f42db…`](https://sepolia.basescan.org/tx/0x7f42db6528839777653f8ea803304236f55c89fca286e81c35d332442d664c24) | [`0x9527e6…`](https://sepolia.basescan.org/tx/0x9527e6005b410b26ace9cdb25a8a94db43c8e563a042a22862f6ff252b43ec38) | [`0xffbe9a…`](https://lasna.reactscan.net/tx/0xffbe9a3eb0116d5560db634755cbf9aadbcfeb25f7ed91b0c772545357e32268) | [`0xffbe9a…`](https://lasna.reactscan.net/tx/0xffbe9a3eb0116d5560db634755cbf9aadbcfeb25f7ed91b0c772545357e32268) |
| 195 | no_trade | [`0x94e40c…`](https://lasna.reactscan.net/tx/0x94e40c46937b2235b6903abe006026a4807025f595c9031a13510a2335d2c2c0) | [`0x49b5ae…`](https://sepolia.basescan.org/tx/0x49b5ae7db3e906040603a6dc579eeef07adc0a289c0ec9bdae50953ec226e4d1) | [`0x681ee7…`](https://sepolia.basescan.org/tx/0x681ee79f835457513b504f5aec8745c8301595f441e4c427777aad46aec6c84c) | [`0x4e8b20…`](https://lasna.reactscan.net/tx/0x4e8b2062927a0834f3ebd91a635b51296beec0803dcc302c82a0632480fa9b43) | [`0x4e8b20…`](https://lasna.reactscan.net/tx/0x4e8b2062927a0834f3ebd91a635b51296beec0803dcc302c82a0632480fa9b43) |
| 196 | expired | [`0x5589e9…`](https://lasna.reactscan.net/tx/0x5589e9b67f8b5de85e609c27c16eabd062bb4bbd011b1c70ed03f7391d013388) | [`0x8c2d1c…`](https://sepolia.basescan.org/tx/0x8c2d1ca8caa2d0a1c4f4005aaf56d4a184253d0dab87ed1dd64171408ed0c4d9) | — | — | [`0xb03eaa…`](https://lasna.reactscan.net/tx/0xb03eaa02871f6273b36d815381ac7a24f587ce7fca0e3627274ab1cffcf61f0b) |
| 197 | expired | [`0xb03eaa…`](https://lasna.reactscan.net/tx/0xb03eaa02871f6273b36d815381ac7a24f587ce7fca0e3627274ab1cffcf61f0b) | [`0xafa491…`](https://sepolia.basescan.org/tx/0xafa49150d0531658035edd4786ee1d91902accf5c6163668b33bc910e480d4bd) | — | — | [`0xb1c84d…`](https://lasna.reactscan.net/tx/0xb1c84dece8cf037f69b9d80d4e5db8090c8a1520b573630d39abd29d6a82fe6e) |
| 198 | expired | [`0xb1c84d…`](https://lasna.reactscan.net/tx/0xb1c84dece8cf037f69b9d80d4e5db8090c8a1520b573630d39abd29d6a82fe6e) | [`0x87515c…`](https://sepolia.basescan.org/tx/0x87515c701ca3506d871b082303ca4b605e23c54320bb564af9f17c9c5a5dcca4) | — | — | [`0xc7940c…`](https://lasna.reactscan.net/tx/0xc7940cf2ab61e848b24937edfb8af6e06f6ef77dd407ecc20fa6027683f64888) |
| 199 | expired | [`0xc7940c…`](https://lasna.reactscan.net/tx/0xc7940cf2ab61e848b24937edfb8af6e06f6ef77dd407ecc20fa6027683f64888) | [`0xee68fa…`](https://sepolia.basescan.org/tx/0xee68fa545f7ee76379abc3b02e1a5a68eab74810c58808749c78a11c027f4270) | — | — | [`0xdcb7f6…`](https://lasna.reactscan.net/tx/0xdcb7f6332c62bb3161643cdab2bec99a55d150816e1f897734ff97adef2e13d9) |
| 200 | expired | [`0xdcb7f6…`](https://lasna.reactscan.net/tx/0xdcb7f6332c62bb3161643cdab2bec99a55d150816e1f897734ff97adef2e13d9) | [`0xa9f74f…`](https://sepolia.basescan.org/tx/0xa9f74f3fa05cb834ccf7a5faceb8c9d2a7d68f809ef98185f9f510f674f774d6) | — | — | [`0xf1c2c5…`](https://lasna.reactscan.net/tx/0xf1c2c502f7fb6de7b2ac169a079d3d11fde4c2e3f4d8c945b740338d7410df96) |
| 201 | expired | [`0xf1c2c5…`](https://lasna.reactscan.net/tx/0xf1c2c502f7fb6de7b2ac169a079d3d11fde4c2e3f4d8c945b740338d7410df96) | [`0x2b8296…`](https://sepolia.basescan.org/tx/0x2b82962702efd17b8bf864be307cb7f5ff3596d00f581a26dcd2c9836d46b3d0) | — | — | [`0x1d3af2…`](https://lasna.reactscan.net/tx/0x1d3af2538fe99fa532fc39aad2446e2be333fbe065176ac38f93ecca530d6b6d) |
| 202 | expired | [`0x1d3af2…`](https://lasna.reactscan.net/tx/0x1d3af2538fe99fa532fc39aad2446e2be333fbe065176ac38f93ecca530d6b6d) | [`0x2d34af…`](https://sepolia.basescan.org/tx/0x2d34af3c2d0dfee55a056bf66094c0a8e440c12bf428251249771095d4420405) | — | — | [`0x951596…`](https://lasna.reactscan.net/tx/0x9515965eb9abab5018abd7b815fdfdcbcfaf90c9d8cdd666ae14200c154e625d) |
| 203 | expired | [`0x951596…`](https://lasna.reactscan.net/tx/0x9515965eb9abab5018abd7b815fdfdcbcfaf90c9d8cdd666ae14200c154e625d) | [`0x6b982a…`](https://sepolia.basescan.org/tx/0x6b982a14f49c99c87f1231c5b476b497cfcd4430c09a1fb3738f5c487385e1b7) | — | — | [`0x05b2c3…`](https://lasna.reactscan.net/tx/0x05b2c3e840f1ef51722dbdc7bf0c1b99b8e21e4531996f8bc941eeda0d17eeb3) |
| 204 | expired | [`0x05b2c3…`](https://lasna.reactscan.net/tx/0x05b2c3e840f1ef51722dbdc7bf0c1b99b8e21e4531996f8bc941eeda0d17eeb3) | [`0xb84460…`](https://sepolia.basescan.org/tx/0xb8446096d97192ef75fc23bdb5a4634e65b96f639a1658f783846294a59fd317) | — | — | [`0x5b6c2e…`](https://lasna.reactscan.net/tx/0x5b6c2ed435871b9e7107ec039d5698d9b087eadfcf646ee0d72f1b895aba8352) |
| 205 | expired | [`0x5b6c2e…`](https://lasna.reactscan.net/tx/0x5b6c2ed435871b9e7107ec039d5698d9b087eadfcf646ee0d72f1b895aba8352) | [`0x25480e…`](https://sepolia.basescan.org/tx/0x25480eda898e87f5983e95ced5e6862c79bd504fd8c6c6fb01316e8831401f0f) | — | — | [`0xf48644…`](https://lasna.reactscan.net/tx/0xf486440af78df4a25f8947de9860594424a0acef51275648eabbfe1ebb2d32df) |
| 206 | expired | [`0xf48644…`](https://lasna.reactscan.net/tx/0xf486440af78df4a25f8947de9860594424a0acef51275648eabbfe1ebb2d32df) | [`0x8fa8e9…`](https://sepolia.basescan.org/tx/0x8fa8e9c3c322a0e4be69f52421ccaf9675e21a29a527bac18f5ea9b6236de2fd) | — | — | [`0x19ed1b…`](https://lasna.reactscan.net/tx/0x19ed1b6e24cd72fe67b4cb05c1b7d2b8d5a0e527a9d60ff8fe1c095ce10bf7e0) |
| 207 | no_trade | [`0x19ed1b…`](https://lasna.reactscan.net/tx/0x19ed1b6e24cd72fe67b4cb05c1b7d2b8d5a0e527a9d60ff8fe1c095ce10bf7e0) | [`0x39584c…`](https://sepolia.basescan.org/tx/0x39584cb3c403015ae56d665e09558d8df02ce93af58480eab09d08400ca7f9a6) | [`0x446c90…`](https://sepolia.basescan.org/tx/0x446c908a72369b497f3f3e39a76ff05f5856732ebba205087f691fdafdec02b0) | [`0x10a43f…`](https://lasna.reactscan.net/tx/0x10a43f0fba9f0efeab5b98595caf8ef4a0020798401a4c81421e87e7b9a52b57) | [`0x10a43f…`](https://lasna.reactscan.net/tx/0x10a43f0fba9f0efeab5b98595caf8ef4a0020798401a4c81421e87e7b9a52b57) |
| 208 | expired | [`0x244914…`](https://lasna.reactscan.net/tx/0x244914c207ee294919192dc6aae1f9fc27c532adfa68987a15251bd0e719d71e) | [`0x25503e…`](https://sepolia.basescan.org/tx/0x25503e01875d93a0a6f35ac5828fe703df13097231d0722cbf683dcd6e491d77) | — | — | [`0xf68c7f…`](https://lasna.reactscan.net/tx/0xf68c7fa28ec46b91a98bc90d4e936481a7956ebe5df543cd3bcb1aa665982c95) |
| 209 | expired | [`0xf68c7f…`](https://lasna.reactscan.net/tx/0xf68c7fa28ec46b91a98bc90d4e936481a7956ebe5df543cd3bcb1aa665982c95) | [`0x2765f7…`](https://sepolia.basescan.org/tx/0x2765f7ef585459c5424bfb9cd34aebe834ceabdae7d861631ac8e38ffa3d1f21) | — | — | [`0x0d210c…`](https://lasna.reactscan.net/tx/0x0d210c3f40eb6ae5da0f559f4ef058fbd0c37710f3dadc13df628ae8768913a3) |
| 210 | expired | [`0x0d210c…`](https://lasna.reactscan.net/tx/0x0d210c3f40eb6ae5da0f559f4ef058fbd0c37710f3dadc13df628ae8768913a3) | [`0xf1e6ff…`](https://sepolia.basescan.org/tx/0xf1e6ff9ca4ee7b77ba54798b0894de3ef6bebf9282b5d1196fd4210f4c230176) | — | — | [`0x68c099…`](https://lasna.reactscan.net/tx/0x68c09984d369ab32180b9264aead8ce4f9cec40bc24e92a1d930fc0a89b6ace6) |
| 211 | expired | [`0x68c099…`](https://lasna.reactscan.net/tx/0x68c09984d369ab32180b9264aead8ce4f9cec40bc24e92a1d930fc0a89b6ace6) | [`0x1730d2…`](https://sepolia.basescan.org/tx/0x1730d2f5544d8778f600d7b4f8c201ae4184b0e2d1c0870beae5340d16995415) | — | — | [`0x7511ec…`](https://lasna.reactscan.net/tx/0x7511ec8ac20eec4e32adafea5e996752bba564373b73e2b0e81df429ee1c0798) |
| 212 | expired | [`0x7511ec…`](https://lasna.reactscan.net/tx/0x7511ec8ac20eec4e32adafea5e996752bba564373b73e2b0e81df429ee1c0798) | [`0x952473…`](https://sepolia.basescan.org/tx/0x952473cabf41eb8ca14716916620eb05d7ea87d03767ef32cfd5a08958aba4ac) | — | — | [`0xa99511…`](https://lasna.reactscan.net/tx/0xa995114ec3d96d9977ce615402899d7ac332b72238b171f61c25f57a36f54f9a) |
| 213 | expired | [`0xa99511…`](https://lasna.reactscan.net/tx/0xa995114ec3d96d9977ce615402899d7ac332b72238b171f61c25f57a36f54f9a) | [`0x0bc9e5…`](https://sepolia.basescan.org/tx/0x0bc9e569f6d479d572c6659fe9969c9ab1e8155c955e94a08438017eaacd9791) | — | — | [`0x00a829…`](https://lasna.reactscan.net/tx/0x00a82956f0fe691a3778a9001edf13f8836c683c41dbf41aad7024742a17e550) |
| 214 | expired | [`0x00a829…`](https://lasna.reactscan.net/tx/0x00a82956f0fe691a3778a9001edf13f8836c683c41dbf41aad7024742a17e550) | [`0x5d2145…`](https://sepolia.basescan.org/tx/0x5d2145d011067046ede55460b54a52fbc6ed18db182155def0562d30db8747c3) | — | — | [`0x4007ce…`](https://lasna.reactscan.net/tx/0x4007ce475b01b63a6ba7d841adebbf111b51f2966ef10c1c2d475211eba5033a) |
| 215 | expired | [`0x4007ce…`](https://lasna.reactscan.net/tx/0x4007ce475b01b63a6ba7d841adebbf111b51f2966ef10c1c2d475211eba5033a) | [`0xf5b634…`](https://sepolia.basescan.org/tx/0xf5b634d63e9a9c47150e96189a69da7fbd62cc7580836985557dbb788bc15561) | — | — | [`0x892484…`](https://lasna.reactscan.net/tx/0x89248457cf9bf41535720369e5098050a3831ba02ee8a1e3e762a51379f4dd3b) |
| 216 | expired | [`0x892484…`](https://lasna.reactscan.net/tx/0x89248457cf9bf41535720369e5098050a3831ba02ee8a1e3e762a51379f4dd3b) | [`0xbec25a…`](https://sepolia.basescan.org/tx/0xbec25aaf241d983a9a5cc7fdf232dd66d44bef0489aa62a63bd71dc174d33940) | — | — | [`0x64e3e7…`](https://lasna.reactscan.net/tx/0x64e3e7e88aa09701206df54499f8408637fc00d31a27dddc895049020cf129b8) |
| 217 | expired | [`0x64e3e7…`](https://lasna.reactscan.net/tx/0x64e3e7e88aa09701206df54499f8408637fc00d31a27dddc895049020cf129b8) | [`0xcf40cf…`](https://sepolia.basescan.org/tx/0xcf40cf0db40a850b2511c6ddf3bf02108c0e44edb79e492eb3de13fd882b11bd) | — | — | [`0xa42787…`](https://lasna.reactscan.net/tx/0xa4278719e251991205c835976f091e3bc3707aca700db3eb92e0f2bcf803b5f8) |
| 218 | expired | [`0xa42787…`](https://lasna.reactscan.net/tx/0xa4278719e251991205c835976f091e3bc3707aca700db3eb92e0f2bcf803b5f8) | [`0x21d007…`](https://sepolia.basescan.org/tx/0x21d007597ae61bee4027662cf259e36118442814b98f23ca7f1929e4b7911404) | — | — | [`0x1cad74…`](https://lasna.reactscan.net/tx/0x1cad744b321edda55eedb056f61a6572a02f0cbf7efe9d8c7b3016a7dcdcf55a) |
| 219 | expired | [`0x1cad74…`](https://lasna.reactscan.net/tx/0x1cad744b321edda55eedb056f61a6572a02f0cbf7efe9d8c7b3016a7dcdcf55a) | [`0xa7de44…`](https://sepolia.basescan.org/tx/0xa7de44ab78aaadcdb20b4c2a69d2a684bdc3472b8dd3ba39419a1d5cb255e5c2) | — | — | [`0xecc249…`](https://lasna.reactscan.net/tx/0xecc2496e4d312e1265423322b74219db009065a25e102a9fdd27be41423ac248) |
| 220 | expired | [`0xecc249…`](https://lasna.reactscan.net/tx/0xecc2496e4d312e1265423322b74219db009065a25e102a9fdd27be41423ac248) | [`0x707ead…`](https://sepolia.basescan.org/tx/0x707eadccd078f4b3695af8420927d4708e275f49985ad0e4374269f9dfaf8908) | — | — | [`0xdd9ccb…`](https://lasna.reactscan.net/tx/0xdd9ccbfb407eca57f353c18e938860e217a7d94de5d6caa65fd5797bd90f84f7) |
| 221 | expired | [`0xdd9ccb…`](https://lasna.reactscan.net/tx/0xdd9ccbfb407eca57f353c18e938860e217a7d94de5d6caa65fd5797bd90f84f7) | [`0xa730cd…`](https://sepolia.basescan.org/tx/0xa730cdd29c4dc3d7596cb24ab1aae0e771c66a4db58dd55cfe896c38fe38ecb4) | — | — | [`0xe0dc96…`](https://lasna.reactscan.net/tx/0xe0dc96d315afe140e54f6eef5c7869a0cd7397ce9b429509873f2d93aa087581) |
| 222 | expired | [`0xe0dc96…`](https://lasna.reactscan.net/tx/0xe0dc96d315afe140e54f6eef5c7869a0cd7397ce9b429509873f2d93aa087581) | [`0xbb90f0…`](https://sepolia.basescan.org/tx/0xbb90f0546efc1874857aeebcf42a93389df85d1a917a4de621e0696156f202a3) | — | — | [`0x8f4e5d…`](https://lasna.reactscan.net/tx/0x8f4e5d35e9ad917126a706ebf37a94b88c66987bc51c2f970c54047ef0aab169) |
| 223 | expired | [`0x8f4e5d…`](https://lasna.reactscan.net/tx/0x8f4e5d35e9ad917126a706ebf37a94b88c66987bc51c2f970c54047ef0aab169) | [`0x3f1c80…`](https://sepolia.basescan.org/tx/0x3f1c807510a92c99543d1319fe15db8e7b1ccde3416b3f2ee266137f761cf8ed) | — | — | [`0x63c2a0…`](https://lasna.reactscan.net/tx/0x63c2a06b82ba35235ea0e066e1a0d7b7769e6f6abfb7290db576304f3aa5d4a7) |
| 224 | expired | [`0x63c2a0…`](https://lasna.reactscan.net/tx/0x63c2a06b82ba35235ea0e066e1a0d7b7769e6f6abfb7290db576304f3aa5d4a7) | [`0x8c3e34…`](https://sepolia.basescan.org/tx/0x8c3e34c9294fcd1ac782e3b9092da6257dead0d7634a5b73826ade465759221c) | — | — | [`0x9af52a…`](https://lasna.reactscan.net/tx/0x9af52a36c5beacc8163d52421b4549fe9cb214502860d93660b6b634bd143cbe) |
| 225 | expired | [`0x9af52a…`](https://lasna.reactscan.net/tx/0x9af52a36c5beacc8163d52421b4549fe9cb214502860d93660b6b634bd143cbe) | [`0x6fd862…`](https://sepolia.basescan.org/tx/0x6fd862bb994d00719fdd2d2efda2ff2d68cdbb99acf09165645b9803433457e3) | — | — | [`0x529233…`](https://lasna.reactscan.net/tx/0x52923345c031e786c1adafe08b31d8fc547f8cafce3829045cd586ad160ffdf4) |
| 226 | expired | [`0x529233…`](https://lasna.reactscan.net/tx/0x52923345c031e786c1adafe08b31d8fc547f8cafce3829045cd586ad160ffdf4) | [`0x37aded…`](https://sepolia.basescan.org/tx/0x37aded7fe95661e0f7031b4c100f3de1c0914b6663ef46f044e226a18c0933ea) | — | — | [`0x662316…`](https://lasna.reactscan.net/tx/0x6623163fc32cd61e65ffc8ab84fca570e903e18cd8cc1f7b8ae30be7da844a2e) |
| 227 | expired | [`0x662316…`](https://lasna.reactscan.net/tx/0x6623163fc32cd61e65ffc8ab84fca570e903e18cd8cc1f7b8ae30be7da844a2e) | [`0x157a33…`](https://sepolia.basescan.org/tx/0x157a330702029e7b5720b7d54089e6dc3a179a90eecf3b63f3313e79bd9b4fef) | — | — | [`0xb4e02d…`](https://lasna.reactscan.net/tx/0xb4e02dc53635648f812220f4ae7c37a43d64dd226b285993126fac7eaef12050) |
| 228 | expired | [`0xb4e02d…`](https://lasna.reactscan.net/tx/0xb4e02dc53635648f812220f4ae7c37a43d64dd226b285993126fac7eaef12050) | [`0x2eaebd…`](https://sepolia.basescan.org/tx/0x2eaebd1d870198ab94e7d3eb5c05c8c220bfee8f7aaf284b387b526a6624bad1) | — | — | [`0x50eaf7…`](https://lasna.reactscan.net/tx/0x50eaf73271e6812892b614e836268e21feafeaf949936df1cd682c4feb2340d5) |
| 229 | expired | [`0x50eaf7…`](https://lasna.reactscan.net/tx/0x50eaf73271e6812892b614e836268e21feafeaf949936df1cd682c4feb2340d5) | [`0x0d1443…`](https://sepolia.basescan.org/tx/0x0d1443f9398f32c2b3c0f4cb5683cd69a32476e9a9c997df8e3ef20b74a46a41) | — | — | [`0xc6453f…`](https://lasna.reactscan.net/tx/0xc6453fd46d04e2459c137da1520461ebba6ec9748d90b3bddc47eb900d222b27) |
| 230 | expired | [`0xc6453f…`](https://lasna.reactscan.net/tx/0xc6453fd46d04e2459c137da1520461ebba6ec9748d90b3bddc47eb900d222b27) | [`0x7506e7…`](https://sepolia.basescan.org/tx/0x7506e75aed80ac69d8907363a370563430f485f4e42834c5dcce8d039f0e12a4) | — | — | [`0xaf9faf…`](https://lasna.reactscan.net/tx/0xaf9faf6296848667412b0e5e34446087c758f4ee12140dd0223e9bf8fb6048ca) |
| 231 | expired | [`0xaf9faf…`](https://lasna.reactscan.net/tx/0xaf9faf6296848667412b0e5e34446087c758f4ee12140dd0223e9bf8fb6048ca) | [`0x57f147…`](https://sepolia.basescan.org/tx/0x57f147a8b451de7ca37a16aecb78c9c0c7c4aef97f1fc06478a05109613d8bb8) | — | — | [`0x77d816…`](https://lasna.reactscan.net/tx/0x77d81690dcca4d8adca7e1451bca3203cb4190c2666a2abbc6fe55ab5f081e0f) |
| 232 | expired | [`0x77d816…`](https://lasna.reactscan.net/tx/0x77d81690dcca4d8adca7e1451bca3203cb4190c2666a2abbc6fe55ab5f081e0f) | [`0x3c7cd7…`](https://sepolia.basescan.org/tx/0x3c7cd768f583891f8802e4f78b378479fb22f42f694c6dc060c9e139b63e5a02) | — | — | [`0x54a343…`](https://lasna.reactscan.net/tx/0x54a343996d81ff6a9cc736f7f0a7dfa1be52325fe9bd8fc5f6d1d2dfae599ec5) |
| 233 | expired | [`0x54a343…`](https://lasna.reactscan.net/tx/0x54a343996d81ff6a9cc736f7f0a7dfa1be52325fe9bd8fc5f6d1d2dfae599ec5) | [`0x79e5d0…`](https://sepolia.basescan.org/tx/0x79e5d02a92ed84969c06da919e9a4f61c3c6b0da8cb19583fa191364b1836f86) | — | — | [`0xf34297…`](https://lasna.reactscan.net/tx/0xf342977a41e2f7d68a31b00a7858f6ff0bf8ccb4ededca45767fa14f45eeee2a) |
| 234 | expired | [`0xf34297…`](https://lasna.reactscan.net/tx/0xf342977a41e2f7d68a31b00a7858f6ff0bf8ccb4ededca45767fa14f45eeee2a) | [`0xb2a0c9…`](https://sepolia.basescan.org/tx/0xb2a0c9e2d079ed9c09bc8889447bfcb3d0251a3da0366b5369bbc0aca660ec33) | — | — | [`0x9796ca…`](https://lasna.reactscan.net/tx/0x9796ca79f926883c3415ff26c3243c41d693690e210f5a5410ef0dba5b43fbfe) |
| 235 | expired | [`0x9796ca…`](https://lasna.reactscan.net/tx/0x9796ca79f926883c3415ff26c3243c41d693690e210f5a5410ef0dba5b43fbfe) | [`0xe6a0e0…`](https://sepolia.basescan.org/tx/0xe6a0e05391fbffd1b1ffaf958859aba2b5bb90be014fadf8f3b3eaed0ade727a) | — | — | [`0x062569…`](https://lasna.reactscan.net/tx/0x0625692d89efa2d8553f92bbf1fd540c42c7b91297ac97406ac066fce1814a00) |
| 236 | expired | [`0x062569…`](https://lasna.reactscan.net/tx/0x0625692d89efa2d8553f92bbf1fd540c42c7b91297ac97406ac066fce1814a00) | [`0x4acf38…`](https://sepolia.basescan.org/tx/0x4acf38dbd444b64cef3c1e81c861fb5637b01d09a3950c7cc8ba1696fa3ccf9c) | — | — | [`0xafd88f…`](https://lasna.reactscan.net/tx/0xafd88f8dd96d718e3d0350d07dea198dcbba1e3810bbc1e18e85fc67db7dca23) |
| 237 | expired | [`0xafd88f…`](https://lasna.reactscan.net/tx/0xafd88f8dd96d718e3d0350d07dea198dcbba1e3810bbc1e18e85fc67db7dca23) | [`0x535993…`](https://sepolia.basescan.org/tx/0x535993ed9894cbc311f6ed346e63ba01ddf81366bef75abea665d3e27cae1f8c) | — | — | [`0x58d96e…`](https://lasna.reactscan.net/tx/0x58d96e3226d4777068f0aea9e8f9a33af19a61d9e082e76c2c3a9c2824667229) |
| 238 | expired | [`0x58d96e…`](https://lasna.reactscan.net/tx/0x58d96e3226d4777068f0aea9e8f9a33af19a61d9e082e76c2c3a9c2824667229) | [`0x7c8441…`](https://sepolia.basescan.org/tx/0x7c844190c1444a5a8ce666808b62601548aa9e24b83615858c1071e191e5ac77) | — | — | [`0x58d7ab…`](https://lasna.reactscan.net/tx/0x58d7ab2833fec41bf67cf2382a0868adc43f7962efdfd1488fe5da6cb4d4e5cd) |
| 239 | expired | [`0x58d7ab…`](https://lasna.reactscan.net/tx/0x58d7ab2833fec41bf67cf2382a0868adc43f7962efdfd1488fe5da6cb4d4e5cd) | [`0x4c92fd…`](https://sepolia.basescan.org/tx/0x4c92fd9ac4157e897b90f6db3dcf0ac5c03989225bc5260e0871a53e97eff7eb) | — | — | [`0x4d4659…`](https://lasna.reactscan.net/tx/0x4d4659c94863bcfeab60580e3c52695141af3b0b14cac558c5b3f2eda1b0aa07) |
| 240 | expired | [`0x4d4659…`](https://lasna.reactscan.net/tx/0x4d4659c94863bcfeab60580e3c52695141af3b0b14cac558c5b3f2eda1b0aa07) | [`0x1068ef…`](https://sepolia.basescan.org/tx/0x1068ef0034f9827e3c3fb0d30516b9d9ec684473269201665f50b2be64c1b2a6) | — | — | [`0x7bbf7b…`](https://lasna.reactscan.net/tx/0x7bbf7b4381bf2fb06a1aa110b77228a8dae6a08301ef14d3c70839472f0e4702) |
| 241 | expired | [`0x7bbf7b…`](https://lasna.reactscan.net/tx/0x7bbf7b4381bf2fb06a1aa110b77228a8dae6a08301ef14d3c70839472f0e4702) | [`0xfc7d44…`](https://sepolia.basescan.org/tx/0xfc7d44e4fb50356e68af2af5fa5d53b7fdfb8efe303495491d16d7fd2998395f) | — | — | [`0x0aae24…`](https://lasna.reactscan.net/tx/0x0aae24385d9631bf6a64dd54682d061630f25f498c90c70bfe2eee8b260f46a7) |
| 242 | expired | [`0x0aae24…`](https://lasna.reactscan.net/tx/0x0aae24385d9631bf6a64dd54682d061630f25f498c90c70bfe2eee8b260f46a7) | [`0x5256b9…`](https://sepolia.basescan.org/tx/0x5256b9253d9c24343da99f67594eef4de0bc77f9e844fa521de4dd5ab5b61be7) | — | — | [`0x614096…`](https://lasna.reactscan.net/tx/0x61409654c8e95ed408d818484cc16c6b95c91b452ea130be87f9a3f07875146e) |
| 243 | expired | [`0x614096…`](https://lasna.reactscan.net/tx/0x61409654c8e95ed408d818484cc16c6b95c91b452ea130be87f9a3f07875146e) | [`0x4ce28f…`](https://sepolia.basescan.org/tx/0x4ce28f1353207c95b8b005ddbe48c393e75792c00b18c1a9002342ed77b3f623) | — | — | [`0x59df2b…`](https://lasna.reactscan.net/tx/0x59df2b0ad8da43f2753628670180a6c3f1e59bd8fd4f51bbf74b38acd16e3aa3) |
| 244 | expired | [`0x59df2b…`](https://lasna.reactscan.net/tx/0x59df2b0ad8da43f2753628670180a6c3f1e59bd8fd4f51bbf74b38acd16e3aa3) | [`0x063d5b…`](https://sepolia.basescan.org/tx/0x063d5bce03b43c3883bd920085a2c379ff7ccd0b2c8d67dc7c4676511a8a63da) | — | — | [`0xc0af26…`](https://lasna.reactscan.net/tx/0xc0af26aefebbfefa0ec79ef178b63d020b45bacfb97dba1ac0ccf3e121c9d5de) |
| 245 | expired | [`0xc0af26…`](https://lasna.reactscan.net/tx/0xc0af26aefebbfefa0ec79ef178b63d020b45bacfb97dba1ac0ccf3e121c9d5de) | [`0x79a313…`](https://sepolia.basescan.org/tx/0x79a313580e96229f5ad72ffb361a7bd1741b88b93cf4adec95d059b803c83fd4) | — | — | [`0xcfb237…`](https://lasna.reactscan.net/tx/0xcfb23719b5e93b40f7cf46648422aa3f0deb35368e6b29c4b3d943f0c55196fe) |
| 246 | expired | [`0xcfb237…`](https://lasna.reactscan.net/tx/0xcfb23719b5e93b40f7cf46648422aa3f0deb35368e6b29c4b3d943f0c55196fe) | [`0x0d9e41…`](https://sepolia.basescan.org/tx/0x0d9e41ca19cee7bfdf976ce5bd8941e7571b06d2d8c3f6510d51a4b63befef7f) | — | — | [`0xdd35fa…`](https://lasna.reactscan.net/tx/0xdd35fadf82960fbacf58adf0e1c3f77f09decaf4f5ff0198460767512d6140c9) |
| 247 | expired | [`0xdd35fa…`](https://lasna.reactscan.net/tx/0xdd35fadf82960fbacf58adf0e1c3f77f09decaf4f5ff0198460767512d6140c9) | [`0xa03cfb…`](https://sepolia.basescan.org/tx/0xa03cfb0293b8c6d5c4dad3f903917b2a39e2e24331319c0221dc3cce131f2c07) | — | — | [`0xa29b0b…`](https://lasna.reactscan.net/tx/0xa29b0b4ae842d2a7b56f54de9643aeafedbd8e70a1f28d8a938058f1d47d581c) |
| 248 | no_trade | [`0xa29b0b…`](https://lasna.reactscan.net/tx/0xa29b0b4ae842d2a7b56f54de9643aeafedbd8e70a1f28d8a938058f1d47d581c) | [`0xc00934…`](https://sepolia.basescan.org/tx/0xc009349d23f0eb91e9606b292df00795a4358e6ecc34ee74376d7edfdc86606d) | [`0x224af8…`](https://sepolia.basescan.org/tx/0x224af81702773c5f1ffd8b25ebfd06cb029a47d6a2ad86bce4825571178b7bb9) | [`0x1ee735…`](https://lasna.reactscan.net/tx/0x1ee735cdc3182f16282ecf84a134d6073adc6f798b3e01ad26c0bceaa5523294) | [`0x1ee735…`](https://lasna.reactscan.net/tx/0x1ee735cdc3182f16282ecf84a134d6073adc6f798b3e01ad26c0bceaa5523294) |
| 249 | no_trade | [`0x4e4aed…`](https://lasna.reactscan.net/tx/0x4e4aed4508ee2bc3ee743ca7bfdeb15d9ebcc277a1910f0a90324df534bdcd41) | [`0x6a8c95…`](https://sepolia.basescan.org/tx/0x6a8c95a610845f1a59e7f2b25d2dc732f83c7487535cd9439b42cd51ec935f50) | [`0x78f7bd…`](https://sepolia.basescan.org/tx/0x78f7bd076f1ffbfa255c14e2c0629d71cfc46b5a181e2a3b1f6d79dd1599f0b2) | [`0x55d306…`](https://lasna.reactscan.net/tx/0x55d30601fe426eb4fc0734e2b5dca410035e40feb28dd18c10a5fda8cb377995) | [`0x55d306…`](https://lasna.reactscan.net/tx/0x55d30601fe426eb4fc0734e2b5dca410035e40feb28dd18c10a5fda8cb377995) |
| 250 | no_trade | [`0xf4c112…`](https://lasna.reactscan.net/tx/0xf4c1124c73e81151ff68286758f27e0c782e1f3ccdcdd4094d0f96bd3318b40f) | [`0x91b988…`](https://sepolia.basescan.org/tx/0x91b9889171c69b552d93a9cd0ae68c3c95ea3ec11189a7c0cb4d7dcbb776061c) | [`0x6cb59a…`](https://sepolia.basescan.org/tx/0x6cb59a72987e46b664765a1930baac768935bb6bc5a3230d0becc299ebc8ebd8) | [`0xbb6a0d…`](https://lasna.reactscan.net/tx/0xbb6a0d8a8c8da9e659b27b837bf601d45935d49cba23edae2ade5916ca137e3e) | [`0xbb6a0d…`](https://lasna.reactscan.net/tx/0xbb6a0d8a8c8da9e659b27b837bf601d45935d49cba23edae2ade5916ca137e3e) |
| 251 | no_trade | [`0x6a4099…`](https://lasna.reactscan.net/tx/0x6a409929b8923b624f777a39040daa0d66d183a1aa71e43d9ff934040bdc50a5) | [`0xbd10b8…`](https://sepolia.basescan.org/tx/0xbd10b8076da205154049fea108c6afe382ca2937e45b28371321f88ea4c02e6b) | [`0x1d39b1…`](https://sepolia.basescan.org/tx/0x1d39b1ba96bf2e7330d0c38a500608ed0dc34485500f8c956845db6b4010c0b8) | [`0x9a397e…`](https://lasna.reactscan.net/tx/0x9a397e9c3c486e445e804d14875f9b166236d75c008dd0a68a2a6e59dbdb88d9) | [`0x9a397e…`](https://lasna.reactscan.net/tx/0x9a397e9c3c486e445e804d14875f9b166236d75c008dd0a68a2a6e59dbdb88d9) |
| 252 | no_trade | [`0x01e4a6…`](https://lasna.reactscan.net/tx/0x01e4a65b8b92c5db1132ec139865698ad649cd647d23cbbc649e71fbb26c4b2b) | [`0x5e2abe…`](https://sepolia.basescan.org/tx/0x5e2abeb3cb02fdcf8b51b84fe6ca749429311bc434bafbbeb4d28bb5c6d4b683) | [`0x37eb71…`](https://sepolia.basescan.org/tx/0x37eb71a4fe55b1379c4f87ead143f8d484ccee7aa590f4a0061bf15818b586d4) | [`0xe27ecd…`](https://lasna.reactscan.net/tx/0xe27ecdc56b7e440e6b34414a4d52abe8d02d64e04e4a1fd80f05f5d4f1583db2) | [`0xe27ecd…`](https://lasna.reactscan.net/tx/0xe27ecdc56b7e440e6b34414a4d52abe8d02d64e04e4a1fd80f05f5d4f1583db2) |
| 253 | no_trade | [`0xda0b1d…`](https://lasna.reactscan.net/tx/0xda0b1d4f359459315c6dcad9a6746ea54279914878be814a6b26e9eac3d5d128) | [`0xe1c87b…`](https://sepolia.basescan.org/tx/0xe1c87b5242f542df1d6a5a14308fc00b24c29789ebfbc403efb388d62103dbbd) | [`0x2d4e6c…`](https://sepolia.basescan.org/tx/0x2d4e6cec46ca2fd35b47d8bdf05ee369b3949a692ef818ad89ba022632443612) | [`0xd6c996…`](https://lasna.reactscan.net/tx/0xd6c996ec0752140c3070d63c6212270e01493d1fb4a4df8de22253de89f6801d) | [`0xd6c996…`](https://lasna.reactscan.net/tx/0xd6c996ec0752140c3070d63c6212270e01493d1fb4a4df8de22253de89f6801d) |
| 254 | no_trade | [`0xd6a876…`](https://lasna.reactscan.net/tx/0xd6a87645251c3cca8656c79d050e0860d7b4bc49694ee04435b4af27ac66bb07) | [`0xc71fa9…`](https://sepolia.basescan.org/tx/0xc71fa9ec5c3cf2da6080a6549a46a2fc7b458c07b575a63201b7738b8b6164ad) | [`0x4aea75…`](https://sepolia.basescan.org/tx/0x4aea757111e901e44b8fab186a599462f124c928856c075b0fe10ac87edd3895) | [`0x614c93…`](https://lasna.reactscan.net/tx/0x614c931ca152512dd21b110288f07e92afe90ad00b58977094bd91c38a870c16) | [`0x614c93…`](https://lasna.reactscan.net/tx/0x614c931ca152512dd21b110288f07e92afe90ad00b58977094bd91c38a870c16) |
| 255 | no_trade | [`0x921c41…`](https://lasna.reactscan.net/tx/0x921c412b1dba88834c446e65672c3b1d8f12cbb245e3add4d2c269f06a930287) | [`0xbc746f…`](https://sepolia.basescan.org/tx/0xbc746ff51091eb5aff76682242b2d881e898328c60c85632e4e613d98ed9efaa) | [`0xc517c8…`](https://sepolia.basescan.org/tx/0xc517c8d1beaca9c7d67de1c7940453d30b0d32c7024b91116ecf487a0e4098b3) | [`0xb0fc21…`](https://lasna.reactscan.net/tx/0xb0fc219ef3101cbe3a3120422f59f5570512b2013de89c0cdbd292c7bf96aace) | [`0xb0fc21…`](https://lasna.reactscan.net/tx/0xb0fc219ef3101cbe3a3120422f59f5570512b2013de89c0cdbd292c7bf96aace) |
| 256 | no_trade | [`0x89e987…`](https://lasna.reactscan.net/tx/0x89e987ee4a334f31a760f3bddd2421bc2d3449e8a64540f87e98700867dcc513) | [`0xcf7965…`](https://sepolia.basescan.org/tx/0xcf79650ed817056228297b300d68a3c940a2653dfdcf64d6bb500c50655eca44) | [`0xb71e0b…`](https://sepolia.basescan.org/tx/0xb71e0be35547f9a1a2a08992c03a2ae71b442e66ff45ef3b73d825cd2eba9cb0) | [`0x795920…`](https://lasna.reactscan.net/tx/0x795920eb51930d523855d46a32f0875154eb72e48596a74acba4dc86f63ba9dd) | [`0x795920…`](https://lasna.reactscan.net/tx/0x795920eb51930d523855d46a32f0875154eb72e48596a74acba4dc86f63ba9dd) |
| 257 | no_trade | [`0xa5e76a…`](https://lasna.reactscan.net/tx/0xa5e76afe7d2f76eaf6ad923796cd929566d3d3e4058933225a1f94b89b02b686) | [`0x0b3b1d…`](https://sepolia.basescan.org/tx/0x0b3b1d06ef46ca8a3f02a4be7b8dbe94423b7b13ee55e5051baddf2e655cdefd) | [`0x14c569…`](https://sepolia.basescan.org/tx/0x14c5697644224d74e092eae4bc30a0e5a98ff851bf5a56037421f551938f9693) | [`0x24db52…`](https://lasna.reactscan.net/tx/0x24db524a942f70bb5dd7c03cecdce38f81f8ebe8ff12acc32f300c37fb1fabcb) | [`0x24db52…`](https://lasna.reactscan.net/tx/0x24db524a942f70bb5dd7c03cecdce38f81f8ebe8ff12acc32f300c37fb1fabcb) |
| 258 | expired | [`0x3325da…`](https://lasna.reactscan.net/tx/0x3325dacc7280b3a172c836cf5c0afb5b7094e4c9db678783e936d6006585b965) | [`0x131558…`](https://sepolia.basescan.org/tx/0x131558de394b28dd5d45c3a73092240872b0830ae65c2dd0eb2a0094a1329a56) | — | — | [`0x8c4541…`](https://lasna.reactscan.net/tx/0x8c45415e9393db82ec28736928b37f42a872a6ba3ebc239aa9c0867f369d3a9b) |
| 259 | expired | [`0x8c4541…`](https://lasna.reactscan.net/tx/0x8c45415e9393db82ec28736928b37f42a872a6ba3ebc239aa9c0867f369d3a9b) | [`0x818f93…`](https://sepolia.basescan.org/tx/0x818f93b160e9fa9a5a1d6572ce74abdc2afcc72c8b8885369cca24e657274fc4) | — | — | [`0x82ea35…`](https://lasna.reactscan.net/tx/0x82ea35e986a3fd09b76107884e0fa84df71d1b0b04414237244f8fe9f9f859b0) |
| 260 | expired | [`0x82ea35…`](https://lasna.reactscan.net/tx/0x82ea35e986a3fd09b76107884e0fa84df71d1b0b04414237244f8fe9f9f859b0) | [`0x2a6b84…`](https://sepolia.basescan.org/tx/0x2a6b843195e240724d89e999a9b48146340307b0e32a20739d8311b1bf7c30ce) | — | — | [`0x7017e4…`](https://lasna.reactscan.net/tx/0x7017e44c6bfeac3227f1a8a6c96ae7acb1255a14f4246f8ed14f4918cfb77d1f) |
| 261 | expired | [`0x7017e4…`](https://lasna.reactscan.net/tx/0x7017e44c6bfeac3227f1a8a6c96ae7acb1255a14f4246f8ed14f4918cfb77d1f) | [`0x43ff32…`](https://sepolia.basescan.org/tx/0x43ff3235a6460084f4e1ff9e71fc4e6051d01cbd9d8bfb73ede36221e0c65ab1) | — | — | [`0xc66875…`](https://lasna.reactscan.net/tx/0xc66875a28a205734b72d8723100cc86825103fba53effab2ffa64267f4d8e231) |
| 262 | expired | [`0xc66875…`](https://lasna.reactscan.net/tx/0xc66875a28a205734b72d8723100cc86825103fba53effab2ffa64267f4d8e231) | [`0x05e43d…`](https://sepolia.basescan.org/tx/0x05e43d3446d7b601fe6306619d64939c80ff9d8f4d02ac8b2e13537c77924f2e) | — | — | [`0x85e793…`](https://lasna.reactscan.net/tx/0x85e7935d13c0bcf0355d2f548a42cc8e57422e2aae210a85f007608a16d3a769) |
| 263 | expired | [`0x85e793…`](https://lasna.reactscan.net/tx/0x85e7935d13c0bcf0355d2f548a42cc8e57422e2aae210a85f007608a16d3a769) | [`0xeb2bfa…`](https://sepolia.basescan.org/tx/0xeb2bfa84aa28616312e2d6f14e71145620aee0163b38130620d0515ce7c3c63c) | — | — | [`0x1d4288…`](https://lasna.reactscan.net/tx/0x1d428895e4e016ebc40754dbbc6d5dc0a7c257b81248dc5bc5ba0c98a0dee098) |
| 264 | expired | [`0x1d4288…`](https://lasna.reactscan.net/tx/0x1d428895e4e016ebc40754dbbc6d5dc0a7c257b81248dc5bc5ba0c98a0dee098) | [`0x32f981…`](https://sepolia.basescan.org/tx/0x32f9813ae8fa8f677dfae6a3b6d6ba50cf23954ac64aa3a822d8b0cc32312427) | — | — | [`0xefcb3d…`](https://lasna.reactscan.net/tx/0xefcb3dfc43f2b6d8f2fcad7d4d09778bd8da0194d1cbf31f857786e82fac3c12) |
| 265 | expired | [`0xefcb3d…`](https://lasna.reactscan.net/tx/0xefcb3dfc43f2b6d8f2fcad7d4d09778bd8da0194d1cbf31f857786e82fac3c12) | [`0x3c1104…`](https://sepolia.basescan.org/tx/0x3c11040229459ea4b69ed4d0479737a52d38ac479553210cc3db94ba097bc1b2) | — | — | [`0x0e4b27…`](https://lasna.reactscan.net/tx/0x0e4b27af5392cc65ffd71e8bfc5efe71fca48e602931c2db1c42be940822b307) |
| 266 | expired | [`0x0e4b27…`](https://lasna.reactscan.net/tx/0x0e4b27af5392cc65ffd71e8bfc5efe71fca48e602931c2db1c42be940822b307) | [`0x1edec6…`](https://sepolia.basescan.org/tx/0x1edec6a842703e2e64a6a1fcb033754edd0a2a786c365eea3f561f173f192cfb) | — | — | [`0xf5e753…`](https://lasna.reactscan.net/tx/0xf5e753647140277011e80b9b06a5b1934d5f48e0ef756467f2731b355e84b338) |
| 267 | expired | [`0xf5e753…`](https://lasna.reactscan.net/tx/0xf5e753647140277011e80b9b06a5b1934d5f48e0ef756467f2731b355e84b338) | [`0xbc0695…`](https://sepolia.basescan.org/tx/0xbc06951e4b7d2b7cfe2571beef267fafd8115572abc6d8453978142e9bb8f785) | — | — | [`0x3ec83b…`](https://lasna.reactscan.net/tx/0x3ec83b180bc635339d1e7dfe9497addfab93327c0159c76ce4fae282bb230fee) |
| 268 | expired | [`0x3ec83b…`](https://lasna.reactscan.net/tx/0x3ec83b180bc635339d1e7dfe9497addfab93327c0159c76ce4fae282bb230fee) | [`0xe0e8c3…`](https://sepolia.basescan.org/tx/0xe0e8c3545800166e1d9c475df3c19ad6b88a26d43af585e704bd57af764436af) | — | — | [`0xcf1381…`](https://lasna.reactscan.net/tx/0xcf1381dda654e5c555fc69471841c8368cf90b85fae0e12e4876a4048ed37212) |
| 269 | expired | [`0xcf1381…`](https://lasna.reactscan.net/tx/0xcf1381dda654e5c555fc69471841c8368cf90b85fae0e12e4876a4048ed37212) | [`0x2e3329…`](https://sepolia.basescan.org/tx/0x2e33299987967b1db73aeb2d56ba3689b216ef1b69cac38c2b10eda3603ba94e) | — | — | [`0xec96c3…`](https://lasna.reactscan.net/tx/0xec96c34595cb8fe230aad002c891b8c7100b4f1e3e5b9944c6c082bcfd3fe391) |
| 270 | expired | [`0xec96c3…`](https://lasna.reactscan.net/tx/0xec96c34595cb8fe230aad002c891b8c7100b4f1e3e5b9944c6c082bcfd3fe391) | [`0x0fde67…`](https://sepolia.basescan.org/tx/0x0fde67e688d1695c56bf82c7a853198b3ced41252719346a304684b7da4d778b) | — | — | [`0x7fd6c5…`](https://lasna.reactscan.net/tx/0x7fd6c5dee04ac40f8d1440794b0eeb7cf32563b7967f9439ea8f9199ae999840) |
| 271 | expired | [`0x7fd6c5…`](https://lasna.reactscan.net/tx/0x7fd6c5dee04ac40f8d1440794b0eeb7cf32563b7967f9439ea8f9199ae999840) | [`0xfed62d…`](https://sepolia.basescan.org/tx/0xfed62d98b5fede34c037a4314b062597537ce933c5fa0af4c304d52c184125c6) | — | — | [`0x61b556…`](https://lasna.reactscan.net/tx/0x61b556009cb13e709e6e08418b98c0a04054a19eeaa22a8e09e7ee2a120ad9bd) |
| 272 | expired | [`0x61b556…`](https://lasna.reactscan.net/tx/0x61b556009cb13e709e6e08418b98c0a04054a19eeaa22a8e09e7ee2a120ad9bd) | [`0xb6eb38…`](https://sepolia.basescan.org/tx/0xb6eb38bb360e9de6094510eb312aba045ce166ac7546e5868d64273f91338c47) | — | — | [`0xbd2423…`](https://lasna.reactscan.net/tx/0xbd2423512ef72aad97f450a89bcb8f8add0ab1ca833cd2f476cd39ee7c1a8c4a) |
| 273 | expired | [`0xbd2423…`](https://lasna.reactscan.net/tx/0xbd2423512ef72aad97f450a89bcb8f8add0ab1ca833cd2f476cd39ee7c1a8c4a) | [`0x9108ea…`](https://sepolia.basescan.org/tx/0x9108eaf717fcebbd160e0b1a6d3f043a1e0696e285e4449181a5d6e6e3adc9a9) | — | — | [`0xb75143…`](https://lasna.reactscan.net/tx/0xb751435193f14deefc5ab394d5f174b661a0368fb4f9db7c4b5dae5e6c107e03) |
| 274 | expired | [`0xb75143…`](https://lasna.reactscan.net/tx/0xb751435193f14deefc5ab394d5f174b661a0368fb4f9db7c4b5dae5e6c107e03) | [`0x86689c…`](https://sepolia.basescan.org/tx/0x86689c491f9ff1b986d41f082196320c26ac84dda090a4593167f59cf45563d6) | — | — | [`0x3859c0…`](https://lasna.reactscan.net/tx/0x3859c048c16e41b845e2382fb6a01397f014edf56d2e518637dafeeadb94a6c8) |
| 275 | expired | [`0x3859c0…`](https://lasna.reactscan.net/tx/0x3859c048c16e41b845e2382fb6a01397f014edf56d2e518637dafeeadb94a6c8) | [`0x15f468…`](https://sepolia.basescan.org/tx/0x15f4689613ed75f773c56cd8865f2ed8f7ccbdd8006ab72a145a37162f3533ea) | — | — | [`0x204a05…`](https://lasna.reactscan.net/tx/0x204a058357e4c775f9e5fb78dcc8a20eac35f55079e4a8d5129531753bd91f54) |
| 276 | expired | [`0x204a05…`](https://lasna.reactscan.net/tx/0x204a058357e4c775f9e5fb78dcc8a20eac35f55079e4a8d5129531753bd91f54) | [`0x0640b5…`](https://sepolia.basescan.org/tx/0x0640b5185a5c26ffd6849424abe78ed2176a1aa6eceb2a79e71412501f21ca69) | — | — | [`0xf9a113…`](https://lasna.reactscan.net/tx/0xf9a113aea9a285d376143f0e5f0fd0858c81f4c8dcd64b3ad51029d23a800928) |
| 277 | expired | [`0xf9a113…`](https://lasna.reactscan.net/tx/0xf9a113aea9a285d376143f0e5f0fd0858c81f4c8dcd64b3ad51029d23a800928) | [`0xf3a805…`](https://sepolia.basescan.org/tx/0xf3a805073b4149ef7dc8d33f42399f123ca38eb760c541927bbbf8ab32424417) | — | — | [`0x4c5834…`](https://lasna.reactscan.net/tx/0x4c58348f41b2aa3c21074df418bf056437a2f6d3f4397a74d74b0817816f32a9) |
| 278 | expired | [`0x4c5834…`](https://lasna.reactscan.net/tx/0x4c58348f41b2aa3c21074df418bf056437a2f6d3f4397a74d74b0817816f32a9) | [`0xda3223…`](https://sepolia.basescan.org/tx/0xda3223afa326bf28d2917c33d96afb01cd6644882a1a3bf1502f7a376b307c4b) | — | — | [`0xf02aae…`](https://lasna.reactscan.net/tx/0xf02aaee4729b9e479a8c77586452f6d2b2716311f80e708254ac014fdd76e298) |
| 279 | expired | [`0xf02aae…`](https://lasna.reactscan.net/tx/0xf02aaee4729b9e479a8c77586452f6d2b2716311f80e708254ac014fdd76e298) | [`0x5bbe0b…`](https://sepolia.basescan.org/tx/0x5bbe0b85d3918c27af75aaa63cbee95bb943c366ba9ae06e326a484b1fceb2c8) | — | — | [`0xb09a98…`](https://lasna.reactscan.net/tx/0xb09a9807fb4d4ddfee1bccbe342080ead294e7028b05b45955138d0bb46c2b54) |
| 280 | expired | [`0xb09a98…`](https://lasna.reactscan.net/tx/0xb09a9807fb4d4ddfee1bccbe342080ead294e7028b05b45955138d0bb46c2b54) | [`0x464ac0…`](https://sepolia.basescan.org/tx/0x464ac0f994a5b68405f066a5fae5afd6114a7c5ae13dcb00d1e6fea31055bbac) | — | — | [`0xec8def…`](https://lasna.reactscan.net/tx/0xec8def826d4bd9d66cb80ac5cdc36f5dbda73fa179fbdbb9d9c8c78c01fee575) |
| 281 | expired | [`0xec8def…`](https://lasna.reactscan.net/tx/0xec8def826d4bd9d66cb80ac5cdc36f5dbda73fa179fbdbb9d9c8c78c01fee575) | [`0x8dc079…`](https://sepolia.basescan.org/tx/0x8dc079d5437caf8bd46ab8bfe52a960c9fe52fa0b6d9dffc4f276194626a6fb8) | — | — | [`0x05a533…`](https://lasna.reactscan.net/tx/0x05a5336cc9d94b25a9daedd026fc30da4593a1d4082e66c3d47ca1918a7622f6) |
| 282 | expired | [`0x05a533…`](https://lasna.reactscan.net/tx/0x05a5336cc9d94b25a9daedd026fc30da4593a1d4082e66c3d47ca1918a7622f6) | [`0xf4e2e5…`](https://sepolia.basescan.org/tx/0xf4e2e59465fe7a0ff6058624336d6c7d07326e1dfa1d567e6683617ab31816bb) | — | — | [`0x6a9eab…`](https://lasna.reactscan.net/tx/0x6a9eab994083fdcdd7cbcf6fb26f953b5e69b429c52dbce5a3b8357ee0dd2d46) |
| 283 | expired | [`0x6a9eab…`](https://lasna.reactscan.net/tx/0x6a9eab994083fdcdd7cbcf6fb26f953b5e69b429c52dbce5a3b8357ee0dd2d46) | [`0xff2073…`](https://sepolia.basescan.org/tx/0xff207395d5081d52ac0912fefdc0300ea8508d7a3a86027c0622877f6f2f7fcc) | — | — | [`0x498470…`](https://lasna.reactscan.net/tx/0x49847030f3c798672d9f18ce6a7bac12202fd1dcdea58a1db6600304c11cc69d) |
| 284 | expired | [`0x498470…`](https://lasna.reactscan.net/tx/0x49847030f3c798672d9f18ce6a7bac12202fd1dcdea58a1db6600304c11cc69d) | [`0xe14641…`](https://sepolia.basescan.org/tx/0xe1464150b5e0f8d453c2d621ea1abf08d532e29d2f4a62d696f3220ab3a29160) | — | — | [`0xce61ee…`](https://lasna.reactscan.net/tx/0xce61ee29a29bfe0e06a321732a845ff1ddbea7064e91d79ed06af1ce1023fd2e) |
| 285 | expired | [`0xce61ee…`](https://lasna.reactscan.net/tx/0xce61ee29a29bfe0e06a321732a845ff1ddbea7064e91d79ed06af1ce1023fd2e) | [`0xd97fc4…`](https://sepolia.basescan.org/tx/0xd97fc441f5bc2a011bb38cddc141f4df9b2367f9908daee6179e92904e188910) | — | — | [`0x836534…`](https://lasna.reactscan.net/tx/0x8365344c86633d39ac1b14068a7c4ca9ea7df49f01f4ad9aa1e23edf331f9586) |
| 286 | expired | [`0x836534…`](https://lasna.reactscan.net/tx/0x8365344c86633d39ac1b14068a7c4ca9ea7df49f01f4ad9aa1e23edf331f9586) | [`0x5ac9de…`](https://sepolia.basescan.org/tx/0x5ac9de96c12d695afea32112e5e9491fae7885452a869bbe10b4d39e90addf5b) | — | — | [`0xb9e641…`](https://lasna.reactscan.net/tx/0xb9e64178e1195493ced3bd7562f667153cb88c6b89c27f09d7cc75748474b0d7) |
| 287 | expired | [`0xb9e641…`](https://lasna.reactscan.net/tx/0xb9e64178e1195493ced3bd7562f667153cb88c6b89c27f09d7cc75748474b0d7) | [`0xcf894b…`](https://sepolia.basescan.org/tx/0xcf894b9f24a7dae18a4c920ba46679197a19987e731361fe36ae4955370ee072) | — | — | [`0x12f8b1…`](https://lasna.reactscan.net/tx/0x12f8b1a0c2e7a024bafa01aa09f75c7e9bebd6cd14ecff2700fec6f4924a32b9) |
| 288 | expired | [`0x12f8b1…`](https://lasna.reactscan.net/tx/0x12f8b1a0c2e7a024bafa01aa09f75c7e9bebd6cd14ecff2700fec6f4924a32b9) | [`0x25d142…`](https://sepolia.basescan.org/tx/0x25d142f35ac234c03d7c08fcd2aacd113925beb56d390a0f540479fffe550b2b) | — | — | [`0x7928ea…`](https://lasna.reactscan.net/tx/0x7928ea7be3c384713fc093d24a7bfbf61464694eadef26340aa19387d4d7d799) |
| 289 | expired | [`0x7928ea…`](https://lasna.reactscan.net/tx/0x7928ea7be3c384713fc093d24a7bfbf61464694eadef26340aa19387d4d7d799) | [`0x641580…`](https://sepolia.basescan.org/tx/0x641580c90f6247bbe2bf68605d31485bd8cd13a24df79837b1edfacf69c011ea) | — | — | [`0x246d0a…`](https://lasna.reactscan.net/tx/0x246d0a514329258792f649d6cf8cd5a060f97a7b779ed1fe6a99f15706ea0573) |
| 290 | expired | [`0x246d0a…`](https://lasna.reactscan.net/tx/0x246d0a514329258792f649d6cf8cd5a060f97a7b779ed1fe6a99f15706ea0573) | [`0x407fb8…`](https://sepolia.basescan.org/tx/0x407fb84ca12d9ba2aff73052d03c79b407c7c69fa371be0c8b21523acfcc1791) | — | — | [`0x0b8c3f…`](https://lasna.reactscan.net/tx/0x0b8c3fab2ec4fdf1a4e325385415ef26be6155e03aee7e24aab77af209d979e1) |
| 291 | expired | [`0x0b8c3f…`](https://lasna.reactscan.net/tx/0x0b8c3fab2ec4fdf1a4e325385415ef26be6155e03aee7e24aab77af209d979e1) | [`0xca2e9e…`](https://sepolia.basescan.org/tx/0xca2e9eb22ce90891a741eb573debfb2e5e9b9f55256d352cc6fbba46803dae29) | — | — | [`0x2b35aa…`](https://lasna.reactscan.net/tx/0x2b35aa70cdceb6aa36226101162bbb6736bc09ac2e3576ec9f48d32094bdd214) |
| 292 | expired | [`0x2b35aa…`](https://lasna.reactscan.net/tx/0x2b35aa70cdceb6aa36226101162bbb6736bc09ac2e3576ec9f48d32094bdd214) | [`0xb3cfb0…`](https://sepolia.basescan.org/tx/0xb3cfb06533efdbcda21badc8b80e7204815c582cedd5a61aeef3a1f3845f69a3) | — | — | [`0x6399d9…`](https://lasna.reactscan.net/tx/0x6399d992274ebeb23840588a46231e0e58d016e1356c6f113384a8c84c790eda) |
| 293 | rejected | [`0x6399d9…`](https://lasna.reactscan.net/tx/0x6399d992274ebeb23840588a46231e0e58d016e1356c6f113384a8c84c790eda) | [`0x2f748c…`](https://sepolia.basescan.org/tx/0x2f748ca216cf3ec21bfae07811122405c0c0228e631b6a49ea41407000ea4026) | [`0xde8c81…`](https://sepolia.basescan.org/tx/0xde8c8146d922fbfdf5ea6c3e0c315adbbc1a1f37c70db3737711fa00346ee58a) | [`0x377d2e…`](https://lasna.reactscan.net/tx/0x377d2ee43d6db803c816053f9388b285d34ee0abc2c1853c46f2ffae257298dc) | [`0x377d2e…`](https://lasna.reactscan.net/tx/0x377d2ee43d6db803c816053f9388b285d34ee0abc2c1853c46f2ffae257298dc) · [`0xcae300…`](https://lasna.reactscan.net/tx/0xcae30026b168c99af4f1e1e451dcc256f961f77efd0bbda221ed819ba9004869) |
| 294 | expired | [`0xcae300…`](https://lasna.reactscan.net/tx/0xcae30026b168c99af4f1e1e451dcc256f961f77efd0bbda221ed819ba9004869) | [`0x2a0515…`](https://sepolia.basescan.org/tx/0x2a0515642f327b6b091028f2e3ee24c85133b7a2e3b7ca88b8178ad3a4662270) | — | — | [`0xdddad4…`](https://lasna.reactscan.net/tx/0xdddad43ff83bb562742527bdabb57c41b4194ce65da95a9facde74d406366a7b) |
| 295 | expired | [`0xdddad4…`](https://lasna.reactscan.net/tx/0xdddad43ff83bb562742527bdabb57c41b4194ce65da95a9facde74d406366a7b) | [`0x96523c…`](https://sepolia.basescan.org/tx/0x96523cfe3517f3bca8908a609e58098aa4bfed3779b28139bf7e49f40172d56d) | — | — | [`0x03597b…`](https://lasna.reactscan.net/tx/0x03597b4fe85470dd8cbe703306ec5532bdca6d18d17eeed39317facd42472669) |
| 296 | expired | [`0x03597b…`](https://lasna.reactscan.net/tx/0x03597b4fe85470dd8cbe703306ec5532bdca6d18d17eeed39317facd42472669) | [`0x1d98bb…`](https://sepolia.basescan.org/tx/0x1d98bb12f4da914d7e9fa3b5ee2b5a7a2199686a7a328178e84b3267bfed7636) | — | — | [`0xdad832…`](https://lasna.reactscan.net/tx/0xdad83262326024f91323aa096fa0624e7ec7151ea29f782de10a4787a05198c8) |
| 297 | expired | [`0xdad832…`](https://lasna.reactscan.net/tx/0xdad83262326024f91323aa096fa0624e7ec7151ea29f782de10a4787a05198c8) | [`0xeae75b…`](https://sepolia.basescan.org/tx/0xeae75b68a50ea88d6bf966a2a7e1efd8e1ba5c2663885d7b066a8e3fff34abd9) | — | — | [`0x64a0c7…`](https://lasna.reactscan.net/tx/0x64a0c7cad4219893097ffe492325ad273a15aa4969899464a21d34573259a8e2) |
| 298 | expired | [`0x64a0c7…`](https://lasna.reactscan.net/tx/0x64a0c7cad4219893097ffe492325ad273a15aa4969899464a21d34573259a8e2) | [`0x53067f…`](https://sepolia.basescan.org/tx/0x53067fb4ea437c34b00a7b759b0b9c1c609be5d3ad8d9a881b9c4e5b6bdd87af) | — | — | [`0x0e1e9b…`](https://lasna.reactscan.net/tx/0x0e1e9b77d59dc153841a24912554cc79d25cd1d4a0c0e8ee3335590c288227f3) |
| 299 | expired | [`0x0e1e9b…`](https://lasna.reactscan.net/tx/0x0e1e9b77d59dc153841a24912554cc79d25cd1d4a0c0e8ee3335590c288227f3) | [`0x5dc4ea…`](https://sepolia.basescan.org/tx/0x5dc4ea0df5c59ab4631adb8d156b8322be775c944da899b4fff419beb62217e2) | — | — | [`0x3bb173…`](https://lasna.reactscan.net/tx/0x3bb17397a6485453f48af8785c37235717468d6b983058d1c43288e7c91fa4e2) |
| 300 | expired | [`0x3bb173…`](https://lasna.reactscan.net/tx/0x3bb17397a6485453f48af8785c37235717468d6b983058d1c43288e7c91fa4e2) | [`0xd04955…`](https://sepolia.basescan.org/tx/0xd04955917d515f9995b7c6c8c6ef77375441dcf9dbb0b79345a628b2f21f08e0) | — | — | [`0xb9865c…`](https://lasna.reactscan.net/tx/0xb9865c41d972c88dc94aa5597321c0298a13bd30878ea6138e16e163cee32e47) |
| 301 | expired | [`0xb9865c…`](https://lasna.reactscan.net/tx/0xb9865c41d972c88dc94aa5597321c0298a13bd30878ea6138e16e163cee32e47) | [`0x33ba42…`](https://sepolia.basescan.org/tx/0x33ba422c71de09d16bdb82e7390d42f0bcdf27fc51f128383083a16c7c22b4e2) | — | — | [`0x8edd04…`](https://lasna.reactscan.net/tx/0x8edd045fc1e35d842a99d31990e0e234694f2b836cb4cb204f417528bd94120a) |
| 302 | expired | [`0x8edd04…`](https://lasna.reactscan.net/tx/0x8edd045fc1e35d842a99d31990e0e234694f2b836cb4cb204f417528bd94120a) | [`0xc9af97…`](https://sepolia.basescan.org/tx/0xc9af97da093b97b965e53cb6c14b2f8dc5d6ee3875bd730129371034bda86b7b) | — | — | [`0xe8b4fc…`](https://lasna.reactscan.net/tx/0xe8b4fc28b06984da483458eb8714840cda09e41a1e9d381941cf3b0fb8b677dd) |
| 303 | no_trade | [`0xe8b4fc…`](https://lasna.reactscan.net/tx/0xe8b4fc28b06984da483458eb8714840cda09e41a1e9d381941cf3b0fb8b677dd) | [`0x508fbf…`](https://sepolia.basescan.org/tx/0x508fbf0b03620129574b0687391ef84811a6170f39381502dfa51b87d399e3f6) | [`0x5ddfed…`](https://sepolia.basescan.org/tx/0x5ddfed35cc47ed136ebe65f11234e357f65ae7899f6abe7bd8a1fbb4a30de524) | [`0xcb36c4…`](https://lasna.reactscan.net/tx/0xcb36c458bcf48625a2dc867513ea3d1fafd59b41de8d2603dad04ec63548c204) | [`0xcb36c4…`](https://lasna.reactscan.net/tx/0xcb36c458bcf48625a2dc867513ea3d1fafd59b41de8d2603dad04ec63548c204) |
| 304 | expired | [`0xcefdd2…`](https://lasna.reactscan.net/tx/0xcefdd2bec5588fc5f65b21acd603e99ccec2a2617c62736235a0b900cf23d157) | [`0x889c05…`](https://sepolia.basescan.org/tx/0x889c05be84d97b0a8643745b124ff56142ac5a8ed92784491d22e2bf35fb2501) | — | — | [`0x699593…`](https://lasna.reactscan.net/tx/0x69959366f9d70968668b5acac000cdc6d287bc7ec223df59bd057ec62ae5707d) |
| 305 | no_trade | [`0x699593…`](https://lasna.reactscan.net/tx/0x69959366f9d70968668b5acac000cdc6d287bc7ec223df59bd057ec62ae5707d) | [`0x1271a6…`](https://sepolia.basescan.org/tx/0x1271a6fa272534a718740d97ba14a8ad5dc8dd04a3114d6fb84d81c852c44be2) | [`0x231123…`](https://sepolia.basescan.org/tx/0x2311231efe1d342ca6ef26cf8deb9a765897b806114b749a1e53dd116b002c15) | [`0xa7f109…`](https://lasna.reactscan.net/tx/0xa7f109e301637f7b63f3f63677f43c2b6d4caca9277a97c11a13908802dba8ee) | [`0xa7f109…`](https://lasna.reactscan.net/tx/0xa7f109e301637f7b63f3f63677f43c2b6d4caca9277a97c11a13908802dba8ee) |
| 306 | no_trade | [`0x475329…`](https://lasna.reactscan.net/tx/0x4753290ce4c230729f943b0c32590f1bb4f4d6fe67df5d5fcb129441cfc24892) | [`0xd4b636…`](https://sepolia.basescan.org/tx/0xd4b636bcb829d8c401362e63d6d3eb16e91bdf79ddad0e41878755785a8ac9c1) | [`0x146eec…`](https://sepolia.basescan.org/tx/0x146eec970397eca8917a4e57bc76bea8fa7839df6bcc5338b34df91704fb9d8d) | [`0x0b2588…`](https://lasna.reactscan.net/tx/0x0b25881acf89b7e288cd5973758697ebbb844573ce89c751c773b043c9ff6629) | [`0x0b2588…`](https://lasna.reactscan.net/tx/0x0b25881acf89b7e288cd5973758697ebbb844573ce89c751c773b043c9ff6629) |
| 307 | no_trade | [`0xf34d25…`](https://lasna.reactscan.net/tx/0xf34d252d6906f0a6ccb5b1d8b0e74588e4dc8d8befd768d48f17791bb366994b) | [`0xc53317…`](https://sepolia.basescan.org/tx/0xc5331775e008b86906e8fedafefa06c5f63438765fdd7e1bd1b946686ba9c2a5) | [`0x3cdbd9…`](https://sepolia.basescan.org/tx/0x3cdbd9aa8e173a129f896e0ec234eeb657ddacf06cadf0ab126e15a070630111) | [`0x2c5ce4…`](https://lasna.reactscan.net/tx/0x2c5ce4114a8b8978b19ac441ee58b6fdeda9f982d7e379eee6949ad6d8504d31) | [`0x2c5ce4…`](https://lasna.reactscan.net/tx/0x2c5ce4114a8b8978b19ac441ee58b6fdeda9f982d7e379eee6949ad6d8504d31) |
| 308 | no_trade | [`0xf6462e…`](https://lasna.reactscan.net/tx/0xf6462e6b76e6af51c4ebbb051ed2d8d856547d2cec08a6de999a078fd985ce65) | [`0xca0de2…`](https://sepolia.basescan.org/tx/0xca0de2c5310ed89b1a3eab808e2eaf431d0a56a7ae783c0fbfd29858b1bdf7fa) | [`0xd5d5e9…`](https://sepolia.basescan.org/tx/0xd5d5e9067e064e7a8d4970187d9806a4f68c5ece94c3d10d7f9ed1e0b323919e) | [`0x3f8bf9…`](https://lasna.reactscan.net/tx/0x3f8bf936951a07976ce56c4ca60d1a44fe8f085c51f3ee73f51d9cc7a4c4f031) | [`0x3f8bf9…`](https://lasna.reactscan.net/tx/0x3f8bf936951a07976ce56c4ca60d1a44fe8f085c51f3ee73f51d9cc7a4c4f031) |
| 309 | expired | [`0x9cd4fe…`](https://lasna.reactscan.net/tx/0x9cd4fef1089d32a582df380d36ce57533ba4ff1ca907186fc4ed97d4fb639e33) | [`0x695bdb…`](https://sepolia.basescan.org/tx/0x695bdb17e80b6105c3191653165b76a8b0b93f458d28b18eea835804fcb7d54e) | — | — | [`0x7a7ff8…`](https://lasna.reactscan.net/tx/0x7a7ff861d9d16db79a8af6ce8c3e2008906014f81278a2362c06e42734e4850e) |
| 310 | expired | [`0x7a7ff8…`](https://lasna.reactscan.net/tx/0x7a7ff861d9d16db79a8af6ce8c3e2008906014f81278a2362c06e42734e4850e) | [`0xd4181b…`](https://sepolia.basescan.org/tx/0xd4181bb51a17482300ba9d65cbe89352800caad092be65a4174471bfe1159e40) | — | — | [`0xfe30e2…`](https://lasna.reactscan.net/tx/0xfe30e276e8e565a9675fbfd7eef5bdd84a44c592dfcc0d0e9bdcd8ce88f4a78c) |
| 311 | expired | [`0xfe30e2…`](https://lasna.reactscan.net/tx/0xfe30e276e8e565a9675fbfd7eef5bdd84a44c592dfcc0d0e9bdcd8ce88f4a78c) | [`0xcd9d54…`](https://sepolia.basescan.org/tx/0xcd9d5412108f9f0096adba68814195cebb998c3b054accbbe2b92350d70c7efc) | — | — | [`0xec30de…`](https://lasna.reactscan.net/tx/0xec30dedf8a9fc17d9f53e84b29bd23370dd9629c477ce97fcf66b0df881b4a29) |
| 312 | expired | [`0xec30de…`](https://lasna.reactscan.net/tx/0xec30dedf8a9fc17d9f53e84b29bd23370dd9629c477ce97fcf66b0df881b4a29) | [`0x885979…`](https://sepolia.basescan.org/tx/0x885979ed8cd97854b9dddf0cfec4f9a46fd2786f36f3b3cfc0a20f7d5d7be2ba) | — | — | [`0xf3b179…`](https://lasna.reactscan.net/tx/0xf3b179ebfac3fabf1966282efd4dcfd870b778add3f42a76e973a1ed06637f26) |
| 313 | expired | [`0xf3b179…`](https://lasna.reactscan.net/tx/0xf3b179ebfac3fabf1966282efd4dcfd870b778add3f42a76e973a1ed06637f26) | [`0x2a490c…`](https://sepolia.basescan.org/tx/0x2a490c2d0424b132788932c4bed4d78a2852a0eb4a38216c857ef5665d17d084) | — | — | [`0x77bb44…`](https://lasna.reactscan.net/tx/0x77bb44db42f79444e7646bc7f3208c8e1d5eacfa3444e134dd845dea53a7fb74) |
| 314 | expired | [`0x77bb44…`](https://lasna.reactscan.net/tx/0x77bb44db42f79444e7646bc7f3208c8e1d5eacfa3444e134dd845dea53a7fb74) | [`0x6cbd60…`](https://sepolia.basescan.org/tx/0x6cbd60b373f987f8a1491f7141e7ba1718171c0be1d590747749909e4885655f) | — | — | [`0xf087a1…`](https://lasna.reactscan.net/tx/0xf087a1856bda3dd8d67e5ed5c4a0068df982fba9bb8e44d16a82e8ecf6150e09) |
| 315 | expired | [`0xf087a1…`](https://lasna.reactscan.net/tx/0xf087a1856bda3dd8d67e5ed5c4a0068df982fba9bb8e44d16a82e8ecf6150e09) | [`0xa4bee0…`](https://sepolia.basescan.org/tx/0xa4bee0ac18e672df9f2a9728aa8ad3c20fa7c53e3637137e6cec8382468beb51) | — | — | [`0x09ec2f…`](https://lasna.reactscan.net/tx/0x09ec2fe765be1b451e36cd5adde0b1e7ad65f199fae8753d1352a72c2622609c) |
| 316 | expired | [`0x09ec2f…`](https://lasna.reactscan.net/tx/0x09ec2fe765be1b451e36cd5adde0b1e7ad65f199fae8753d1352a72c2622609c) | [`0x4d3d29…`](https://sepolia.basescan.org/tx/0x4d3d295af8f39fd825679dc34cddc2654caab4df8af6e27c9fc4068a242bb6bc) | — | — | [`0x8ecabd…`](https://lasna.reactscan.net/tx/0x8ecabd74f46e259e1923eb1aa4a486f859d5caff87715f4d3c94df88ca70f6a2) |
| 317 | no_trade | [`0x8ecabd…`](https://lasna.reactscan.net/tx/0x8ecabd74f46e259e1923eb1aa4a486f859d5caff87715f4d3c94df88ca70f6a2) | [`0x31da51…`](https://sepolia.basescan.org/tx/0x31da51fff28a0b1ecc1d7590118ff4ceb2167f05927a5c532c51b8d8b0e41982) | [`0xed406c…`](https://sepolia.basescan.org/tx/0xed406c1d55ed036ef154085f49d41b520f996f2f578a1433c2af6f4a46cd228f) | [`0x5083ae…`](https://lasna.reactscan.net/tx/0x5083ae1beafa115593c946aca7c2eb635811d8e9f312f7337efc69b2b15046a6) | [`0x5083ae…`](https://lasna.reactscan.net/tx/0x5083ae1beafa115593c946aca7c2eb635811d8e9f312f7337efc69b2b15046a6) |
| 318 | no_trade | [`0xb6ab4f…`](https://lasna.reactscan.net/tx/0xb6ab4fa98d9e7b246d2965ae049d743f92ed26e9afc1891be9ed2d7ad048c19f) | [`0x456529…`](https://sepolia.basescan.org/tx/0x456529ac498b85317a35fd7141d8a211e1910be887f1bafffa0b3a498697a5a5) | [`0xb6130d…`](https://sepolia.basescan.org/tx/0xb6130d3b5f8bbccba0f3ce69b77175f06bfd45b81bca4490bfc66e7f92a45797) | [`0xf45490…`](https://lasna.reactscan.net/tx/0xf454904fd0bd1cd3d587c4bf07dbe3ea529c5e927174cafef6bf1ca381c2cdd1) | [`0xf45490…`](https://lasna.reactscan.net/tx/0xf454904fd0bd1cd3d587c4bf07dbe3ea529c5e927174cafef6bf1ca381c2cdd1) |
| 319 | no_trade | [`0x1fbb6f…`](https://lasna.reactscan.net/tx/0x1fbb6f25236fb1e9a9d67e4eb806c235d57cdedb23857e5d75c6e22b538e071b) | [`0x748f90…`](https://sepolia.basescan.org/tx/0x748f90a3a9c9e1f94d858769e29dcf1c2ff5331e6866f094a76fc43287dda721) | [`0x83d6ca…`](https://sepolia.basescan.org/tx/0x83d6cacfaf03b038cd3a8fc52733f3a1cdad1ecf5de7a7c0c116b6ae23530ff8) | [`0x7bbf05…`](https://lasna.reactscan.net/tx/0x7bbf0582d74147e69a3afc0b0ad73be90a7f3e6f10ee954b5ae127be0bda9dcc) | [`0x7bbf05…`](https://lasna.reactscan.net/tx/0x7bbf0582d74147e69a3afc0b0ad73be90a7f3e6f10ee954b5ae127be0bda9dcc) |
| 320 | no_trade | [`0xc99958…`](https://lasna.reactscan.net/tx/0xc9995830a3b47fd3800524c0cb1b58ceb6e72d2eaf48651a8aaa07c985e89918) | [`0xfd7592…`](https://sepolia.basescan.org/tx/0xfd75926217c4cf64d841b392cc1e46b9d920631a2c7707d36e300f05d5547b65) | [`0xe2fe7d…`](https://sepolia.basescan.org/tx/0xe2fe7df0b372f1c3d678407086ef87560bfd773098de7bc49be3259eb78a960c) | [`0xceddc8…`](https://lasna.reactscan.net/tx/0xceddc818788d10b66d1828024b64cd2b9ee3bcfd66c294f173f6fad18b46f39f) | [`0xceddc8…`](https://lasna.reactscan.net/tx/0xceddc818788d10b66d1828024b64cd2b9ee3bcfd66c294f173f6fad18b46f39f) |
| 321 | no_trade | [`0x0cbd7d…`](https://lasna.reactscan.net/tx/0x0cbd7df1c7c488a3af743fbd6a5578aaabe8299ade89264947f62ee667e1daac) | [`0xa8e9f8…`](https://sepolia.basescan.org/tx/0xa8e9f8dc3e7642cc4f410bd275042e1f66ba4c82574daa121717070c1d77cf38) | [`0x977582…`](https://sepolia.basescan.org/tx/0x9775823bac7186a6acaa57d2f532d0f2ac19999261caf95ea356de3b23d5cec0) | [`0x07f154…`](https://lasna.reactscan.net/tx/0x07f154a0f410443915a624c38a7206d5294fea0f8e8508d35c57926988c23de1) | [`0x07f154…`](https://lasna.reactscan.net/tx/0x07f154a0f410443915a624c38a7206d5294fea0f8e8508d35c57926988c23de1) |
| 322 | no_trade | [`0x4b39c3…`](https://lasna.reactscan.net/tx/0x4b39c39ec55b979239cef7767800987b3bff463322c43d6f2c6efd4f5378b9f2) | [`0x20f8df…`](https://sepolia.basescan.org/tx/0x20f8dffc8e0d6a96fa73949c2c1f81ce48513bbdb1ff328b2ecc60a77fca3490) | [`0xcfdeef…`](https://sepolia.basescan.org/tx/0xcfdeef8b5f6b4c4d055ac6b0e73d27315fb3afe501e075a701a7315f1290a9bf) | [`0x0996d1…`](https://lasna.reactscan.net/tx/0x0996d1dd0e850a20b6d0811f2b3ec0b1ac89d3bae77fd3aae4bf74253cc1c45f) | [`0x0996d1…`](https://lasna.reactscan.net/tx/0x0996d1dd0e850a20b6d0811f2b3ec0b1ac89d3bae77fd3aae4bf74253cc1c45f) |
| 323 | no_trade | [`0xb98848…`](https://lasna.reactscan.net/tx/0xb98848d894c67ebf869f3092c47bb9cd3fced211d8b97b4b1ab1b930910f900e) | [`0xf3c1dd…`](https://sepolia.basescan.org/tx/0xf3c1dd8c91a238f7855ccd748f89b5bc23bebd97e02c72db643fa6da69098002) | [`0x563e45…`](https://sepolia.basescan.org/tx/0x563e456614caf75fafcf7223132c54ef4cc74527b8261d79c1d95cb99c2f56a9) | [`0xf3f390…`](https://lasna.reactscan.net/tx/0xf3f390ea48af2fb4dfc1201002f54854d55c5ee34ef5c55190a7b7cdc02cb1b7) | [`0xf3f390…`](https://lasna.reactscan.net/tx/0xf3f390ea48af2fb4dfc1201002f54854d55c5ee34ef5c55190a7b7cdc02cb1b7) |
| 324 | no_trade | [`0xe9048d…`](https://lasna.reactscan.net/tx/0xe9048d17ea77a0c5f2631116123072b7f03390dd31f71b6d6aeb52aee61e8294) | [`0xb9ce05…`](https://sepolia.basescan.org/tx/0xb9ce0545399103476ae029dd9b6c7adf3869feff435b821c2bf09f507ed8bf2e) | [`0xfdc3fe…`](https://sepolia.basescan.org/tx/0xfdc3fe032b65120f43b84a414505df6bd3f3d106f44548bdfc0e464b6227609a) | [`0x10b478…`](https://lasna.reactscan.net/tx/0x10b4782472b403f0ab53cdcfdda1a6348319a77a74da36ff89aa9784409b4f52) | [`0x10b478…`](https://lasna.reactscan.net/tx/0x10b4782472b403f0ab53cdcfdda1a6348319a77a74da36ff89aa9784409b4f52) |
| 325 | no_trade | [`0x5390ea…`](https://lasna.reactscan.net/tx/0x5390eaeb78145a981110cce45f710b3dd1bffe903d322f63c350c5715cfb153f) | [`0xad28d1…`](https://sepolia.basescan.org/tx/0xad28d12ef98dce60d899fe365d21c956950e83819d5889b09df5cfe5f5924506) | [`0x9e62a3…`](https://sepolia.basescan.org/tx/0x9e62a3c7183af8ea3a397aa701288af1628a76c42fcc8ae635dd72a10fd95abf) | [`0x4fa9f6…`](https://lasna.reactscan.net/tx/0x4fa9f6aed8d864d0779e485674d18dbb8e7c25f6cb8d0ade4ddc762811b29484) | [`0x4fa9f6…`](https://lasna.reactscan.net/tx/0x4fa9f6aed8d864d0779e485674d18dbb8e7c25f6cb8d0ade4ddc762811b29484) |
| 326 | no_trade | [`0x0d7091…`](https://lasna.reactscan.net/tx/0x0d7091e352b2b529e9c24b82ba707f955adce9d72740112d5402af684438a566) | [`0x5cdd2d…`](https://sepolia.basescan.org/tx/0x5cdd2d5c146ff16ff05d2197b9899403dac3ec014731fa3f264e9e51d167ea75) | [`0xc998ed…`](https://sepolia.basescan.org/tx/0xc998edc52efefbcf4a1a6a8ee6d01dc1afa22219d14c5a097c876d608cad3ca7) | [`0x530421…`](https://lasna.reactscan.net/tx/0x5304211d717bd15fc2bafa25ea410083f0e7edcd28d5edef851c29958d8d4cf7) | [`0x530421…`](https://lasna.reactscan.net/tx/0x5304211d717bd15fc2bafa25ea410083f0e7edcd28d5edef851c29958d8d4cf7) |
| 327 | no_trade | [`0x0266b6…`](https://lasna.reactscan.net/tx/0x0266b6c21b914378a13584a00a02cf4e0c6d47f6068e6a8560acd59feeb93b92) | [`0xad8b6a…`](https://sepolia.basescan.org/tx/0xad8b6a88a252dd4dda6604c94423e39d834f890a394ad3a9a8727adf0d2184c0) | [`0x6a9765…`](https://sepolia.basescan.org/tx/0x6a9765b0990da92f007a11b2f8af680af4874ebe3e02d4774f03671a1edbd165) | [`0xd146e5…`](https://lasna.reactscan.net/tx/0xd146e5ad00e52553ec86df75379bb0e6655773721c5f421dc8bbcf2715c79d18) | [`0xd146e5…`](https://lasna.reactscan.net/tx/0xd146e5ad00e52553ec86df75379bb0e6655773721c5f421dc8bbcf2715c79d18) |
| 328 | no_trade | [`0x11f139…`](https://lasna.reactscan.net/tx/0x11f1393023d2a2da6eb5e97dd47977a3dd6a61246804bdc229bbbd7fabc07b5c) | [`0x6befc9…`](https://sepolia.basescan.org/tx/0x6befc989b9b7e3871cb85a533ad474fa9edf2f516a72f8ad0579716503eb4026) | [`0xeab162…`](https://sepolia.basescan.org/tx/0xeab162c4f11775308c315a57477242d81d350b8a23f600f9e27fe2d991ffaffb) | [`0xdf7e2e…`](https://lasna.reactscan.net/tx/0xdf7e2ef7faa1b7e8da2b4756ac130ceaa94275368cd56adb9cdd3e9026db1520) | [`0xdf7e2e…`](https://lasna.reactscan.net/tx/0xdf7e2ef7faa1b7e8da2b4756ac130ceaa94275368cd56adb9cdd3e9026db1520) |
| 329 | expired | [`0xd22cb7…`](https://lasna.reactscan.net/tx/0xd22cb752447ccc92d15da0888e68d67158f71507e39957c652892ee419b29f4c) | [`0x5ed73b…`](https://sepolia.basescan.org/tx/0x5ed73bfe69fcf93a43c15c5aa128795d22c4b003a2f47c507eee125e37c8cd13) | — | — | [`0x4770a3…`](https://lasna.reactscan.net/tx/0x4770a3306b5d9444d3e0ac31e8d2e4e6211d68ce49f2dac1bfb85ad268d030bd) |
| 330 | rejected | [`0x4770a3…`](https://lasna.reactscan.net/tx/0x4770a3306b5d9444d3e0ac31e8d2e4e6211d68ce49f2dac1bfb85ad268d030bd) | [`0xd92c47…`](https://sepolia.basescan.org/tx/0xd92c472d7c1835fa80efa3372bf49d0780138d49e9e33bae5a06bcf8f3316875) | [`0x9de05d…`](https://sepolia.basescan.org/tx/0x9de05d4d3c5bac29620a8bf38fd0612195016471de90d12a3dd88a45ff10e446) | [`0x96e2eb…`](https://lasna.reactscan.net/tx/0x96e2eba23fe0c920deeda3de4f9a5de5baa29eed59c786d91b7d965f87ae9924) | [`0x96e2eb…`](https://lasna.reactscan.net/tx/0x96e2eba23fe0c920deeda3de4f9a5de5baa29eed59c786d91b7d965f87ae9924) · [`0x42bd66…`](https://lasna.reactscan.net/tx/0x42bd66daa74021cfc3032040900954d7290dc5237925327de8ebf96682ba2753) |
| 331 | expired | [`0x42bd66…`](https://lasna.reactscan.net/tx/0x42bd66daa74021cfc3032040900954d7290dc5237925327de8ebf96682ba2753) | [`0xe2623d…`](https://sepolia.basescan.org/tx/0xe2623d508aea130a68dead96d9763208d4c7068e34c47a15070dca9fa13d9dde) | — | — | [`0xe611b4…`](https://lasna.reactscan.net/tx/0xe611b4b98045237918110e3eb319e291f6c56245c282220b3f36cfe2c875fad4) |
| 332 | no_trade | [`0xe611b4…`](https://lasna.reactscan.net/tx/0xe611b4b98045237918110e3eb319e291f6c56245c282220b3f36cfe2c875fad4) | [`0xd36cfe…`](https://sepolia.basescan.org/tx/0xd36cfe0c58d765bdb4e6fa4e33e900d4f4847dc4a42f1420b9659ebb2f68e3ac) | [`0x7d4596…`](https://sepolia.basescan.org/tx/0x7d4596cd82339537b707284eae2e9b4c7b19362a7ff0ffb9852f6ce21a6d85f7) | [`0xfe8c50…`](https://lasna.reactscan.net/tx/0xfe8c5054e1262e1417e5a2ac323cbac7eee032d371aad2599870708cf8b524f3) | [`0xfe8c50…`](https://lasna.reactscan.net/tx/0xfe8c5054e1262e1417e5a2ac323cbac7eee032d371aad2599870708cf8b524f3) |
| 333 | no_trade | [`0x064451…`](https://lasna.reactscan.net/tx/0x0644515de49c3a0758b8d702272875537f8b22b2a07dc50e114b8deadd5498b7) | [`0xf1ffb3…`](https://sepolia.basescan.org/tx/0xf1ffb3810cdcd196b5cf5ff1e6f6cd0389815c69378f54790f401dd0e92d52f4) | [`0x2bb44f…`](https://sepolia.basescan.org/tx/0x2bb44f92b88b47fc0dffd3a82614f1ed22753dc1867615df7210f18edc7bb570) | [`0x9d2210…`](https://lasna.reactscan.net/tx/0x9d2210434fcd2c63dd8afcd86b5da358b6c55d59db3cd52dd625f34b17dc1ec8) | [`0x9d2210…`](https://lasna.reactscan.net/tx/0x9d2210434fcd2c63dd8afcd86b5da358b6c55d59db3cd52dd625f34b17dc1ec8) |
| 334 | no_trade | [`0x1813ff…`](https://lasna.reactscan.net/tx/0x1813ff225a3005e99945d4ada5bb45b5a583c53e5e74ca1cf73769639beac2bd) | [`0xeea11c…`](https://sepolia.basescan.org/tx/0xeea11cdf7fbaa4b392b805b96e17cc70193a4826788acb42c04bb2bf242a4f5f) | [`0xd567a5…`](https://sepolia.basescan.org/tx/0xd567a53abe59dd469ee612a8d98c2dd81eddbc10ef3b8436bd1309bbb6d3393b) | [`0x403f4b…`](https://lasna.reactscan.net/tx/0x403f4be9fffd08c91689f41f67a06abe659928d9f4b4cbdeb488398d2c2fecda) | [`0x403f4b…`](https://lasna.reactscan.net/tx/0x403f4be9fffd08c91689f41f67a06abe659928d9f4b4cbdeb488398d2c2fecda) |
| 335 | no_trade | [`0x1399ce…`](https://lasna.reactscan.net/tx/0x1399cebfcb2650f66be1956484ed287f3276d8f552db7efa86a3bec88b4d4627) | [`0x2dd479…`](https://sepolia.basescan.org/tx/0x2dd479ee3fbc439d450889784a9142fa8b673fd0d07d3a9709b80f8e119edba7) | [`0x0fb350…`](https://sepolia.basescan.org/tx/0x0fb3504b9b266ee8725303b031841112cd666dc1e59ca99860f994912d80ec86) | [`0x65f5e9…`](https://lasna.reactscan.net/tx/0x65f5e9a101075e8217d2a46ecd9363e0226e4876e0241b1880bf9d785279045c) | [`0x65f5e9…`](https://lasna.reactscan.net/tx/0x65f5e9a101075e8217d2a46ecd9363e0226e4876e0241b1880bf9d785279045c) |
| 336 | no_trade | [`0xa1cf7d…`](https://lasna.reactscan.net/tx/0xa1cf7d9b1d9ecb1c5d4a50253d02f6ac585b12edf49fa296fc89feadb5f1d97c) | [`0x7759f1…`](https://sepolia.basescan.org/tx/0x7759f13f6d786a0ac1c36d8fdc7197ae505f3bf30c7e450b9b43336023eb2d08) | [`0xd20d40…`](https://sepolia.basescan.org/tx/0xd20d400b0eb8bdb31d0732cf0c4ce443ec8ec29ae68e7c522f9d94f6138265cc) | [`0x0eaa8c…`](https://lasna.reactscan.net/tx/0x0eaa8cbc40e9279abb79e5ff6dc5b8ec36c6d62725184d60f243b612a9d86193) | [`0x0eaa8c…`](https://lasna.reactscan.net/tx/0x0eaa8cbc40e9279abb79e5ff6dc5b8ec36c6d62725184d60f243b612a9d86193) |
| 337 | no_trade | [`0x104eb2…`](https://lasna.reactscan.net/tx/0x104eb24009c15321522f0fc26ff95ca89ca1d4b587e8d0625124dd0c11059b28) | [`0xedbf0a…`](https://sepolia.basescan.org/tx/0xedbf0ae4fbfd2afe858c7f04e5f66b37de560a7a31c65bc7ea3d706e87c53f3c) | [`0xa3d961…`](https://sepolia.basescan.org/tx/0xa3d9615c023048b10600565ad290fef7ba508cae5a857fcf53e7a5563dd15563) | [`0xcdd53d…`](https://lasna.reactscan.net/tx/0xcdd53d3bd3514c7c3a9d2c635a0a7e4de4219830bca28363dac5779733820044) | [`0xcdd53d…`](https://lasna.reactscan.net/tx/0xcdd53d3bd3514c7c3a9d2c635a0a7e4de4219830bca28363dac5779733820044) |
| 338 | no_trade | [`0x4ff142…`](https://lasna.reactscan.net/tx/0x4ff1421a200c0a81d78415de69db652e8dddcbbd7c9e2d1b19a70c772f627fa0) | [`0x86722a…`](https://sepolia.basescan.org/tx/0x86722a52253773b96817c8850d9f7f47ff5fbbd3170157cac10acf14dee94878) | [`0x5eaaad…`](https://sepolia.basescan.org/tx/0x5eaaad3576ea4879e12fd8e79b6252d14450750e1f1fbcbe92ece2f2271e23c8) | [`0x9266e6…`](https://lasna.reactscan.net/tx/0x9266e6763f5e5f3dcbf93f6bd533057c7b059f7dfcfe83f649fd53778a2e10ae) | [`0x9266e6…`](https://lasna.reactscan.net/tx/0x9266e6763f5e5f3dcbf93f6bd533057c7b059f7dfcfe83f649fd53778a2e10ae) |
| 339 | no_trade | [`0xe392ba…`](https://lasna.reactscan.net/tx/0xe392baf0e9a0a3d67f79918c7939c3913d556c0c01da1b142dcccb7d2179fa0f) | [`0x1fb329…`](https://sepolia.basescan.org/tx/0x1fb3292eb0ec0b849bec4a1dc3d7e672cb244acf924227848a4392638b1c37c0) | [`0x33c9c6…`](https://sepolia.basescan.org/tx/0x33c9c6529a0ff8f97e015ff6dd7a38063fc774b27a22e5a487346296313d0f24) | [`0x137f68…`](https://lasna.reactscan.net/tx/0x137f68b9c180d96d305305770106d2da16544fd3c606f3a6d120e4c309a550d0) | [`0x137f68…`](https://lasna.reactscan.net/tx/0x137f68b9c180d96d305305770106d2da16544fd3c606f3a6d120e4c309a550d0) |
| 340 | no_trade | [`0xf226bf…`](https://lasna.reactscan.net/tx/0xf226bffd38c9d7dbde38d688a11191db9e8231469222e02c636325a1a2f8a7ef) | [`0xa7b78e…`](https://sepolia.basescan.org/tx/0xa7b78efb861e2827ba6abbd43c7dc34280e954af4cae2c6c5d6784a6f02d8cb0) | [`0x3bb9f4…`](https://sepolia.basescan.org/tx/0x3bb9f4a09c043886b0e29857ed5955be7f9fd8b87c5f320cdb2c3b51433801b7) | [`0xf848f9…`](https://lasna.reactscan.net/tx/0xf848f99449cbfb8258e7f7cfaa24781bc3bac9fbd45c0b899b5b5fdff34912e0) | [`0xf848f9…`](https://lasna.reactscan.net/tx/0xf848f99449cbfb8258e7f7cfaa24781bc3bac9fbd45c0b899b5b5fdff34912e0) |
| 341 | no_trade | [`0x5559df…`](https://lasna.reactscan.net/tx/0x5559dff47e8c04a5d510cd8d31328b417495f124ac5fa7b895f0213d35c0d26d) | [`0x4ff631…`](https://sepolia.basescan.org/tx/0x4ff63144670095cccbd8643a752a0330b999f3e9b00e41e54ce8d07395e7ec8d) | [`0x52d748…`](https://sepolia.basescan.org/tx/0x52d748ded331568c664040636e09fb2638e800ee5170533b4ca3e7bccba2393f) | [`0x5feb16…`](https://lasna.reactscan.net/tx/0x5feb1676c7030ae01afff31f9277673297bf716943f8f1d9d0baec519a4010db) | [`0x5feb16…`](https://lasna.reactscan.net/tx/0x5feb1676c7030ae01afff31f9277673297bf716943f8f1d9d0baec519a4010db) |
| 342 | no_trade | [`0x6deca3…`](https://lasna.reactscan.net/tx/0x6deca31b7eae2daaf60cbcaf6b88028e97914bfd6823383900ecee1dddee4250) | [`0x8cc66e…`](https://sepolia.basescan.org/tx/0x8cc66ecaa369ba005a6ab8f4efad8ed64b08135dd27cc788d0e158dabc54d33e) | [`0x9e247b…`](https://sepolia.basescan.org/tx/0x9e247bac32b4fd7fcf692c2299fcc5f498e036b96d8b212f508330cd6ba901f0) | [`0xb4e5c5…`](https://lasna.reactscan.net/tx/0xb4e5c5168944a93503e45c75f621a91f8fba7b246d440882996c84cd1c0b74f1) | [`0xb4e5c5…`](https://lasna.reactscan.net/tx/0xb4e5c5168944a93503e45c75f621a91f8fba7b246d440882996c84cd1c0b74f1) |
| 343 | expired | [`0xb4b406…`](https://lasna.reactscan.net/tx/0xb4b4063e13a51dc4c4857b57fa40e926d43d4283e3ec569831161e1fc8387d70) | [`0x8061ea…`](https://sepolia.basescan.org/tx/0x8061ea917cafea9e1254a863e53b842e6489866c6ff230ae884d63ae1ef2da9e) | — | — | [`0xa6ec25…`](https://lasna.reactscan.net/tx/0xa6ec251a75cf9de323f87cb916124e474d23358626c376ddb09c2fc9e3d24644) |
| 344 | no_trade | [`0xa6ec25…`](https://lasna.reactscan.net/tx/0xa6ec251a75cf9de323f87cb916124e474d23358626c376ddb09c2fc9e3d24644) | [`0xac8104…`](https://sepolia.basescan.org/tx/0xac8104c8cf3e1591b47a6e44b354356671f62747b8e90d5e845b65221931ac18) | [`0x316d9d…`](https://sepolia.basescan.org/tx/0x316d9dd2b65f0acff9204d6a3fa8852d05290cbe51ce53a194fcedb0039d4bd3) | [`0x29db78…`](https://lasna.reactscan.net/tx/0x29db7886aa3c4a9f6e1a1bc0d4d1f7a352102f465037d500738cfe99e6ff74c4) | [`0x29db78…`](https://lasna.reactscan.net/tx/0x29db7886aa3c4a9f6e1a1bc0d4d1f7a352102f465037d500738cfe99e6ff74c4) |
| 345 | no_trade | [`0x755164…`](https://lasna.reactscan.net/tx/0x755164051f8c0c6d0b3c1fca5b154732407d50dd777a22b7d662e0df40016f73) | [`0xb6f61d…`](https://sepolia.basescan.org/tx/0xb6f61dfe687f509132548078ba174b2b364ca33ed7ff06282543f23403843b61) | [`0xbace4c…`](https://sepolia.basescan.org/tx/0xbace4c58c0994fb7f5ae9bc3bc3bf45ec805e09cfc82da6a7688dfae85dc2576) | [`0xf71e9a…`](https://lasna.reactscan.net/tx/0xf71e9ac35bb84b2261c3ec741f9beed4a4005846778e32e8df572d49d3f43f69) | [`0xf71e9a…`](https://lasna.reactscan.net/tx/0xf71e9ac35bb84b2261c3ec741f9beed4a4005846778e32e8df572d49d3f43f69) |
| 346 | no_trade | [`0x902dc9…`](https://lasna.reactscan.net/tx/0x902dc9076c90c92383377642bb57e12f626a22d1dcb0b51fc6a786200de67bd2) | [`0xda81e1…`](https://sepolia.basescan.org/tx/0xda81e12a6dc0f08261dfc9f45c4eb1d0e0fc122bb6346d0eaaa0c8bc59bddeab) | [`0x488515…`](https://sepolia.basescan.org/tx/0x488515f3b5938afb4966d948c038af2a44f14cc9b491faa2190a42090ba8ad75) | [`0x21c106…`](https://lasna.reactscan.net/tx/0x21c106b89143cd2037377958c840c2cac79a0df4ec6f0843c81ce152a2eab850) | [`0x21c106…`](https://lasna.reactscan.net/tx/0x21c106b89143cd2037377958c840c2cac79a0df4ec6f0843c81ce152a2eab850) |
| 347 | no_trade | [`0x1170b4…`](https://lasna.reactscan.net/tx/0x1170b4c5ac6cee92b63d9913c1cf6cb7acb1eb68eb8cda31a8085584c1fd6387) | [`0x727ad0…`](https://sepolia.basescan.org/tx/0x727ad03e8db6280ef3797ef707543f9ea34b26524c61a45279288b634ca8f176) | [`0xcf7db1…`](https://sepolia.basescan.org/tx/0xcf7db185255bf614b6d0048872577613ba8a11cd31449d5927938d5721bf2434) | [`0xbe28bf…`](https://lasna.reactscan.net/tx/0xbe28bf0d473c99059c9ce83665227bffad582e15cd0e8c68207360f34f67aa9b) | [`0xbe28bf…`](https://lasna.reactscan.net/tx/0xbe28bf0d473c99059c9ce83665227bffad582e15cd0e8c68207360f34f67aa9b) |
| 348 | no_trade | [`0x902a7e…`](https://lasna.reactscan.net/tx/0x902a7e8cddc627e9404d2d6c2d1c1129cdb1ce83a1cbf281a67d77daf2ba9e30) | [`0x121484…`](https://sepolia.basescan.org/tx/0x121484fe603e70f7dc153f8efb3885f9f44b4cf7961b7eed783f3de959a497fd) | [`0xa79511…`](https://sepolia.basescan.org/tx/0xa795116a187fdb35a7ea18ef817569ccd4570857dc78ab9ef3a1267e81fa1ea6) | [`0x6d42c7…`](https://lasna.reactscan.net/tx/0x6d42c70817e15d2008ab5efc71083915eb2b6419a7647071cc1b7833447e17de) | [`0x6d42c7…`](https://lasna.reactscan.net/tx/0x6d42c70817e15d2008ab5efc71083915eb2b6419a7647071cc1b7833447e17de) |
| 349 | no_trade | [`0x19252d…`](https://lasna.reactscan.net/tx/0x19252d7771e1809e7b47bc5e6a952589cf1fc898c9840a0a8e442a2bc78d2c1c) | [`0x0340d8…`](https://sepolia.basescan.org/tx/0x0340d860a68a1b250cef592d312b1c8571708cb1098b24e2b7b5a7a495fa4387) | [`0xec43ee…`](https://sepolia.basescan.org/tx/0xec43eedd9dbd9e98c741f08f6c6cf1d856c40d551cec0fb8e8feb34c03ae135a) | [`0xc0866c…`](https://lasna.reactscan.net/tx/0xc0866cd303bf927d8f520dd9f52b95e4fcee397a9f290943012af6892de04c9b) | [`0xc0866c…`](https://lasna.reactscan.net/tx/0xc0866cd303bf927d8f520dd9f52b95e4fcee397a9f290943012af6892de04c9b) |
| 350 | no_trade | [`0x4bf378…`](https://lasna.reactscan.net/tx/0x4bf378ede7d0f5aba41f0fb41879370424f588df08f178a4a6403f184b4e79b4) | [`0x15a1af…`](https://sepolia.basescan.org/tx/0x15a1afb32cc52007a0fe6678abb78f2a02916397feb61c85f7ab548ca6f87d66) | [`0x5e8b58…`](https://sepolia.basescan.org/tx/0x5e8b58e2398b93b8575a42d3da50951b16033544ff694b5588d5d1eb345ef118) | [`0xdd86ee…`](https://lasna.reactscan.net/tx/0xdd86eee6d6185be673bf1d4161733f109f5bf2771b4e0d482c55d9f27667eac3) | [`0xdd86ee…`](https://lasna.reactscan.net/tx/0xdd86eee6d6185be673bf1d4161733f109f5bf2771b4e0d482c55d9f27667eac3) |
| 351 | no_trade | [`0xbe8209…`](https://lasna.reactscan.net/tx/0xbe82096d794bc5f9ea81de94a8d0e6f9b2a9b4df5d5a6ebea252c3534a60fb8b) | [`0xba1f03…`](https://sepolia.basescan.org/tx/0xba1f03ce4c5ec7fff91771fd00df1d2dcbd12b18fae5bf9a99122332b8caa486) | [`0x1b19c5…`](https://sepolia.basescan.org/tx/0x1b19c5649c7080a8e47b5bcf1c42a325c8164cb39e608a66151a5f8c4ca1aa3b) | [`0xacbf75…`](https://lasna.reactscan.net/tx/0xacbf755f4336f6ce55a3f4e509e3a17f49be808b690cf04687242076b06b41ef) | [`0xacbf75…`](https://lasna.reactscan.net/tx/0xacbf755f4336f6ce55a3f4e509e3a17f49be808b690cf04687242076b06b41ef) |
| 352 | no_trade | [`0x4bbd3e…`](https://lasna.reactscan.net/tx/0x4bbd3eb97dcffd2236415c1b3a74155268d38ec7653db47f4d2b369c497fb6f3) | [`0x30775d…`](https://sepolia.basescan.org/tx/0x30775d33b930c91dce24e2990f532ff3b838fe97ec0cf30206b5a6f8154be578) | [`0x7475f4…`](https://sepolia.basescan.org/tx/0x7475f47c6feceb0af050c1668f0680ce6cdc6889bf5989da7aa03e0d351a5836) | [`0x52a229…`](https://lasna.reactscan.net/tx/0x52a22962ef93792fcaf8e5176f8152b5b70ecfb6089d0c9c764dfa5f1934fd99) | [`0x52a229…`](https://lasna.reactscan.net/tx/0x52a22962ef93792fcaf8e5176f8152b5b70ecfb6089d0c9c764dfa5f1934fd99) |
| 353 | expired | [`0x3d0603…`](https://lasna.reactscan.net/tx/0x3d0603da3f8012b66bb6ea840ba40779da04bb5a85b0578a8ad6e1b37d41b9d9) | [`0x4e6151…`](https://sepolia.basescan.org/tx/0x4e6151b8d469bc2d4b88d6e5023f6ca31d1155b0a5806e5ca7e482a134c17bd1) | — | — | [`0xa8e9fd…`](https://lasna.reactscan.net/tx/0xa8e9fdae973f33f9d23421ae7d5ed8a947ba89d6211eaad339d29552c4c880af) |
| 354 | expired | [`0xa8e9fd…`](https://lasna.reactscan.net/tx/0xa8e9fdae973f33f9d23421ae7d5ed8a947ba89d6211eaad339d29552c4c880af) | [`0x4b5351…`](https://sepolia.basescan.org/tx/0x4b5351d60b32d1f378bb99551cdc133c94d5363a580bd79da5a5caa5b086749f) | — | — | [`0xd807ff…`](https://lasna.reactscan.net/tx/0xd807ff229bcb3d54e89df935393486bfb92c63f7716252ce4fe19584330da484) |
| 355 | expired | [`0xd807ff…`](https://lasna.reactscan.net/tx/0xd807ff229bcb3d54e89df935393486bfb92c63f7716252ce4fe19584330da484) | [`0xc67572…`](https://sepolia.basescan.org/tx/0xc67572d3f191ee0242d0651236c4246e81dfa0ce883fa28ba6de5f91034323f5) | — | — | [`0xab4439…`](https://lasna.reactscan.net/tx/0xab4439739ca165ee89595c3d3c7b9848f47355ad682de468925f115767130c0c) |
| 356 | expired | [`0xab4439…`](https://lasna.reactscan.net/tx/0xab4439739ca165ee89595c3d3c7b9848f47355ad682de468925f115767130c0c) | [`0x4dff2f…`](https://sepolia.basescan.org/tx/0x4dff2f3506080870f3e75cec9a7bf04af0ff474fbcc9d12f0d526a700f8fc7fc) | — | — | [`0x306dd6…`](https://lasna.reactscan.net/tx/0x306dd6092bb7465bfbcdb1c8685161bfba2797a859d76b6e37e5b7f74dedbb56) |
| 357 | expired | [`0x306dd6…`](https://lasna.reactscan.net/tx/0x306dd6092bb7465bfbcdb1c8685161bfba2797a859d76b6e37e5b7f74dedbb56) | [`0xdaa8ca…`](https://sepolia.basescan.org/tx/0xdaa8cae2fc288aa6e468d65a13a110bd3d9b819f48dc555ad53d94700633d006) | — | — | [`0x765d2b…`](https://lasna.reactscan.net/tx/0x765d2b2aac8ef7f8fcd9f5e9afcd8a13d4fdc4fa9a75410746e2bc32170ea6b7) |
| 358 | expired | [`0x765d2b…`](https://lasna.reactscan.net/tx/0x765d2b2aac8ef7f8fcd9f5e9afcd8a13d4fdc4fa9a75410746e2bc32170ea6b7) | [`0x54f834…`](https://sepolia.basescan.org/tx/0x54f8340fd10d7145a97bc60b21a1da86148a7c5515a15220d7ae714e8bbe712a) | — | — | [`0x6c277f…`](https://lasna.reactscan.net/tx/0x6c277f75c68da3860ef6c0df18ba250cef09523cb3ee8c5b82f94673a80c59c8) |
| 359 | expired | [`0x6c277f…`](https://lasna.reactscan.net/tx/0x6c277f75c68da3860ef6c0df18ba250cef09523cb3ee8c5b82f94673a80c59c8) | [`0xffa70f…`](https://sepolia.basescan.org/tx/0xffa70f9da831c91b413056a80933d8d5cd9384de276f486b7dd260df01882129) | — | — | [`0x45ab72…`](https://lasna.reactscan.net/tx/0x45ab72680d1d2af5aa226d10c8601da59a5bfdabc3aaa5468f2ec1197a0d8d27) |
| 360 | expired | [`0x45ab72…`](https://lasna.reactscan.net/tx/0x45ab72680d1d2af5aa226d10c8601da59a5bfdabc3aaa5468f2ec1197a0d8d27) | [`0xfdf347…`](https://sepolia.basescan.org/tx/0xfdf3472a717813f1925e8e6dca7ec542e1d87140fd27775811dd02a4d384ab58) | — | — | [`0x8ce537…`](https://lasna.reactscan.net/tx/0x8ce537958ec1841d14e5af3b4da30229fe63e26c4f891529406735be4ac5b3ed) |
| 361 | expired | [`0x8ce537…`](https://lasna.reactscan.net/tx/0x8ce537958ec1841d14e5af3b4da30229fe63e26c4f891529406735be4ac5b3ed) | [`0x70e3b8…`](https://sepolia.basescan.org/tx/0x70e3b8a24103967fb797663b93567bd23fe9c9b3a217e0d9f20b5183f6559b8c) | — | — | [`0xd59b3e…`](https://lasna.reactscan.net/tx/0xd59b3e1d41b55dfa02e3e93e99f7d6d67e9725ca176f2a8f6a4c8a66545e3129) |
| 362 | expired | [`0xd59b3e…`](https://lasna.reactscan.net/tx/0xd59b3e1d41b55dfa02e3e93e99f7d6d67e9725ca176f2a8f6a4c8a66545e3129) | [`0xb4ccf5…`](https://sepolia.basescan.org/tx/0xb4ccf5b3dc84cabaa4f3b15b16387a69b51060e076d47ea350ef6796becf613c) | — | — | [`0x7cc63e…`](https://lasna.reactscan.net/tx/0x7cc63ed51a3a3c660b8db70450f73c1d6d172f909458feed2c4619f524a08a6a) |
| 363 | expired | [`0x7cc63e…`](https://lasna.reactscan.net/tx/0x7cc63ed51a3a3c660b8db70450f73c1d6d172f909458feed2c4619f524a08a6a) | [`0x03a0fc…`](https://sepolia.basescan.org/tx/0x03a0fc13e03054464538dddbb6f18e79986cab1eeb2261ce1244e235c0edffbb) | — | — | [`0x1ddbb3…`](https://lasna.reactscan.net/tx/0x1ddbb32a6b21aa9c6a0cfbbda5d4694b9b95bb2870d2b522cde2005589e555f0) |
| 364 | expired | [`0x1ddbb3…`](https://lasna.reactscan.net/tx/0x1ddbb32a6b21aa9c6a0cfbbda5d4694b9b95bb2870d2b522cde2005589e555f0) | [`0xbf418b…`](https://sepolia.basescan.org/tx/0xbf418b5fe17e491fccb714051a3882cfe46018e5722f4fd2fb6c3f649ca1a878) | — | — | [`0x88a2dd…`](https://lasna.reactscan.net/tx/0x88a2dd7eb100995ca3bdb7cc6b064f7ba7674b26bad94f9d602621e8b0ec7ee3) |
| 365 | expired | [`0x88a2dd…`](https://lasna.reactscan.net/tx/0x88a2dd7eb100995ca3bdb7cc6b064f7ba7674b26bad94f9d602621e8b0ec7ee3) | [`0x27dbb6…`](https://sepolia.basescan.org/tx/0x27dbb62759901394747a1d53451ed7bb9d5887b4d87492c62ca7d8d00f04f791) | — | — | [`0x436f34…`](https://lasna.reactscan.net/tx/0x436f34e3d9b2be0b0e0328f6cf1c0d2f98e8994c2038da3e37fbeeb0eb4664d2) |
| 366 | expired | [`0x436f34…`](https://lasna.reactscan.net/tx/0x436f34e3d9b2be0b0e0328f6cf1c0d2f98e8994c2038da3e37fbeeb0eb4664d2) | [`0x490b05…`](https://sepolia.basescan.org/tx/0x490b05553f5d2ae072c868315fc7fae5f0feb686588cd2d73948f0ed12c8c042) | — | — | [`0x4d6812…`](https://lasna.reactscan.net/tx/0x4d6812228260034eadfd1e93fffe65bd46944fd57b5f23ee2deac697341efa9f) |
| 367 | expired | [`0x4d6812…`](https://lasna.reactscan.net/tx/0x4d6812228260034eadfd1e93fffe65bd46944fd57b5f23ee2deac697341efa9f) | [`0x235896…`](https://sepolia.basescan.org/tx/0x235896e235aed11d6b5ad68bfa88588a71061396ef4345884b6f88650b315799) | — | — | [`0xf8c06a…`](https://lasna.reactscan.net/tx/0xf8c06a4a5b3f33406af7fb49acab1c65db51c5722f0eb6c6f77532e36a96895a) |
| 368 | expired | [`0xf8c06a…`](https://lasna.reactscan.net/tx/0xf8c06a4a5b3f33406af7fb49acab1c65db51c5722f0eb6c6f77532e36a96895a) | [`0x63dc15…`](https://sepolia.basescan.org/tx/0x63dc154782efa8af1145914baa287b032279386fbdf1d7e8ad4d5c2921b74d1a) | — | — | [`0xd2c573…`](https://lasna.reactscan.net/tx/0xd2c5737829c8678f9863607ed32769bdce4c9ed00f17177e33e11e7da2efac0a) |
| 369 | expired | [`0xd2c573…`](https://lasna.reactscan.net/tx/0xd2c5737829c8678f9863607ed32769bdce4c9ed00f17177e33e11e7da2efac0a) | [`0x5cd8f0…`](https://sepolia.basescan.org/tx/0x5cd8f001d69f6427536b05191407a04f78aa11650b29e8006e145e291db4fde6) | — | — | [`0x8dbe44…`](https://lasna.reactscan.net/tx/0x8dbe44a34029b506a309c08682f3970aa043200ca2963aa8bf2b450faca0632d) |
| 370 | expired | [`0x8dbe44…`](https://lasna.reactscan.net/tx/0x8dbe44a34029b506a309c08682f3970aa043200ca2963aa8bf2b450faca0632d) | [`0xc0e255…`](https://sepolia.basescan.org/tx/0xc0e255424fd91cdf1bda575bf6a17d77b7c634cb42f1d70f34fb70f976ee09bd) | — | — | [`0x315c71…`](https://lasna.reactscan.net/tx/0x315c719987bad7960da28aa1e2940ade78b207ff50d4062346f16694c9eecacc) |
| 371 | expired | [`0x315c71…`](https://lasna.reactscan.net/tx/0x315c719987bad7960da28aa1e2940ade78b207ff50d4062346f16694c9eecacc) | [`0x964b51…`](https://sepolia.basescan.org/tx/0x964b51420b4f0cfec1f0ee3a85b3989fa515702b5453f3f14d7c86f025c1deb9) | — | — | [`0x4a5a2a…`](https://lasna.reactscan.net/tx/0x4a5a2ad6a67b7228df18a5f28e3c9020db9b66cfc0c38b062a4cf0da86054dc6) |
| 372 | expired | [`0x4a5a2a…`](https://lasna.reactscan.net/tx/0x4a5a2ad6a67b7228df18a5f28e3c9020db9b66cfc0c38b062a4cf0da86054dc6) | [`0x66c6ee…`](https://sepolia.basescan.org/tx/0x66c6ee5cd0f0f0e0faba59ff8fac7e1a6e5d0cb5703eefc8a0d042ee24d2bfbd) | — | — | [`0x1c54a9…`](https://lasna.reactscan.net/tx/0x1c54a9396628d9601b22c01b0a773793448e84a4e5a69dce9a2e04e787c023ea) |
| 373 | expired | [`0x1c54a9…`](https://lasna.reactscan.net/tx/0x1c54a9396628d9601b22c01b0a773793448e84a4e5a69dce9a2e04e787c023ea) | [`0x9f0635…`](https://sepolia.basescan.org/tx/0x9f063561041aac3a0814b928af29e35af44479f3d2763b2d488f425dfe54b1f7) | — | — | [`0x7700a1…`](https://lasna.reactscan.net/tx/0x7700a164c66c59a7417349716f4f8959d7723800fe97b9557ef3dc47b29f75e9) |
| 374 | expired | [`0x7700a1…`](https://lasna.reactscan.net/tx/0x7700a164c66c59a7417349716f4f8959d7723800fe97b9557ef3dc47b29f75e9) | [`0x3f9ba1…`](https://sepolia.basescan.org/tx/0x3f9ba1c9264de7572bca2f8b4c4a3862b1f4a7e6de2823874f75c9f98df54683) | — | — | [`0xf4bc58…`](https://lasna.reactscan.net/tx/0xf4bc58344f21498a97aabf55ed07ba2658e0deb2ec50ea2df1762209bbc9cc92) |
| 375 | expired | [`0xf4bc58…`](https://lasna.reactscan.net/tx/0xf4bc58344f21498a97aabf55ed07ba2658e0deb2ec50ea2df1762209bbc9cc92) | [`0x6cfafe…`](https://sepolia.basescan.org/tx/0x6cfafeaa12d98e0eacdfdf4a0e90449c0ce311c7258ad472b80bfb68fc26936c) | — | — | [`0x7f53fc…`](https://lasna.reactscan.net/tx/0x7f53fc6546c8621af7b30edfcdc035a8247566d94d8ede514fe25ed37a12b553) |
| 376 | expired | [`0x7f53fc…`](https://lasna.reactscan.net/tx/0x7f53fc6546c8621af7b30edfcdc035a8247566d94d8ede514fe25ed37a12b553) | [`0x8fd2ec…`](https://sepolia.basescan.org/tx/0x8fd2ec8169165fbcb9a78482cbbc8771052b5da480850321dd0d0dfe61978615) | — | — | [`0x07915d…`](https://lasna.reactscan.net/tx/0x07915d2815a4b2febd910beb0b4acf82909cd5f9005ca0eea108c49b25201fc3) |
| 377 | expired | [`0x07915d…`](https://lasna.reactscan.net/tx/0x07915d2815a4b2febd910beb0b4acf82909cd5f9005ca0eea108c49b25201fc3) | [`0x489015…`](https://sepolia.basescan.org/tx/0x48901582a6c52c4c392bbdf09a98d1660b6f7b77b21a7e117f5be68a0118d116) | — | — | [`0x1a41e0…`](https://lasna.reactscan.net/tx/0x1a41e059cef9a059561a18439dcdbbb92b54bc1bc26f1102190bcefca5b7bd54) |
| 378 | expired | [`0x1a41e0…`](https://lasna.reactscan.net/tx/0x1a41e059cef9a059561a18439dcdbbb92b54bc1bc26f1102190bcefca5b7bd54) | [`0xb3df03…`](https://sepolia.basescan.org/tx/0xb3df0325d8ae18d661082b220231404905688664b5afd76f0d0ad0adfa246ce9) | — | — | [`0x220474…`](https://lasna.reactscan.net/tx/0x22047467516878f34f2ed788654cc30f7bb0152fa0b2640352493fcbbe87e496) |
| 379 | expired | [`0x220474…`](https://lasna.reactscan.net/tx/0x22047467516878f34f2ed788654cc30f7bb0152fa0b2640352493fcbbe87e496) | [`0x40e8ee…`](https://sepolia.basescan.org/tx/0x40e8ee9bd594cfaa4e417df16ad07392e404ed4d56bad9e1e4923dabe02dc3cd) | — | — | [`0xf1e415…`](https://lasna.reactscan.net/tx/0xf1e4152d7bf8d63fdf492d1425ad00d9a69e3bcae8dad2dc04a7c2aec243b143) |
| 380 | expired | [`0xf1e415…`](https://lasna.reactscan.net/tx/0xf1e4152d7bf8d63fdf492d1425ad00d9a69e3bcae8dad2dc04a7c2aec243b143) | [`0xc0e617…`](https://sepolia.basescan.org/tx/0xc0e6177e9bc2aa502e8417a581b8ce5c796842083d4e437190ee62ad046c6c07) | — | — | [`0x4d3b52…`](https://lasna.reactscan.net/tx/0x4d3b52e6aab5f45a1ba5b19cd6894d0241276c3f393f920fdfc777e04f1f2e81) |
| 381 | expired | [`0x4d3b52…`](https://lasna.reactscan.net/tx/0x4d3b52e6aab5f45a1ba5b19cd6894d0241276c3f393f920fdfc777e04f1f2e81) | [`0x7f46ae…`](https://sepolia.basescan.org/tx/0x7f46aedda839f7bd939da9a1e1fc8abe3412ee2731ab6ca9fb5a36c1553c3687) | — | — | [`0xf019c9…`](https://lasna.reactscan.net/tx/0xf019c9767c5440e9692ab3485d32888fa74d548e2c7e55a424d8a32f26f10cb3) |
| 382 | expired | [`0xf019c9…`](https://lasna.reactscan.net/tx/0xf019c9767c5440e9692ab3485d32888fa74d548e2c7e55a424d8a32f26f10cb3) | [`0x01f7a9…`](https://sepolia.basescan.org/tx/0x01f7a912f352b77481044b12f9fd5d3227ed811b8c8155207a977008b212a9c5) | — | — | [`0xfa31bf…`](https://lasna.reactscan.net/tx/0xfa31bf2dda1620e93e41529e35d1267e58ddb110a3f8d1ec3428119ecb4bb164) |
| 383 | expired | [`0xfa31bf…`](https://lasna.reactscan.net/tx/0xfa31bf2dda1620e93e41529e35d1267e58ddb110a3f8d1ec3428119ecb4bb164) | [`0xf4484c…`](https://sepolia.basescan.org/tx/0xf4484cdcecbe4388c85236879443eb7c53270d2f2d0c7b8524e918dfcb139ed9) | — | — | [`0xb4c52a…`](https://lasna.reactscan.net/tx/0xb4c52aa79385aa90ddba14de55acd4d4b5257a72ffeebb0668aeb9994f049b9c) |
| 384 | expired | [`0xb4c52a…`](https://lasna.reactscan.net/tx/0xb4c52aa79385aa90ddba14de55acd4d4b5257a72ffeebb0668aeb9994f049b9c) | [`0x6cb406…`](https://sepolia.basescan.org/tx/0x6cb40644c485c8e10b421cb279cd6317c31b417dd283dad5244410c411806787) | — | — | [`0xe664e8…`](https://lasna.reactscan.net/tx/0xe664e8b6837636a841afd833311eb3509c4d532c8a040331c6a79f588b23e04e) |
| 385 | expired | [`0xe664e8…`](https://lasna.reactscan.net/tx/0xe664e8b6837636a841afd833311eb3509c4d532c8a040331c6a79f588b23e04e) | [`0x6e3e15…`](https://sepolia.basescan.org/tx/0x6e3e15eb9a6f5839de742034197d552018c53ed5e1d759654198fc7680a23359) | — | — | [`0x66f2f5…`](https://lasna.reactscan.net/tx/0x66f2f52a9e143dc94a0bc1c6dc851543c3e0e3c2d93384ec49e64f5478bc60ae) |
| 386 | expired | [`0x66f2f5…`](https://lasna.reactscan.net/tx/0x66f2f52a9e143dc94a0bc1c6dc851543c3e0e3c2d93384ec49e64f5478bc60ae) | [`0xedf054…`](https://sepolia.basescan.org/tx/0xedf054f641d4d31fb763f885775dac65ef0c14168a7e3de30d2ce23b30a0c9d5) | — | — | [`0xbc8ccc…`](https://lasna.reactscan.net/tx/0xbc8ccc291a12d0542d30521e9998cb17b5ee326812a1a3c79108a260b6a77d5f) |
| 387 | expired | [`0xbc8ccc…`](https://lasna.reactscan.net/tx/0xbc8ccc291a12d0542d30521e9998cb17b5ee326812a1a3c79108a260b6a77d5f) | [`0xdb6c8e…`](https://sepolia.basescan.org/tx/0xdb6c8e334587860e0224fc820a6d05412d3c5970b1204e25052cdd1ac4f96627) | — | — | [`0x5edfa8…`](https://lasna.reactscan.net/tx/0x5edfa87d9c73fec281ac5fce592448f07a221a4f862a90078cb5117303ecaf0a) |
| 388 | expired | [`0x5edfa8…`](https://lasna.reactscan.net/tx/0x5edfa87d9c73fec281ac5fce592448f07a221a4f862a90078cb5117303ecaf0a) | [`0x9987ab…`](https://sepolia.basescan.org/tx/0x9987ab6b53e8abecd324dd5df9d439349a94d17255f066a49e63d652b8fb2ddb) | — | — | [`0xa9a69b…`](https://lasna.reactscan.net/tx/0xa9a69b165b74c2afd92cb60c08c160a2952aa92f207a0ed685b3b7162c189a95) |
| 389 | expired | [`0xa9a69b…`](https://lasna.reactscan.net/tx/0xa9a69b165b74c2afd92cb60c08c160a2952aa92f207a0ed685b3b7162c189a95) | [`0x89f880…`](https://sepolia.basescan.org/tx/0x89f880e59f9f361974514514958975dac0ae8a10ef8e4f176e07830605057fe7) | — | — | [`0x5eb3a3…`](https://lasna.reactscan.net/tx/0x5eb3a31aa1e547db74a4f8e67bc23c816dbf03ffa687bd456b3003409353feb0) |
| 390 | expired | [`0x5eb3a3…`](https://lasna.reactscan.net/tx/0x5eb3a31aa1e547db74a4f8e67bc23c816dbf03ffa687bd456b3003409353feb0) | [`0x46ca2a…`](https://sepolia.basescan.org/tx/0x46ca2ab622ab6e9944d008687dcd1e86ad48f9666dd28766746bf5bb6e0824eb) | — | — | [`0x435502…`](https://lasna.reactscan.net/tx/0x4355025cbc300514104ec600b5c87218f2c3f8ae276c9bdf76ebc840f89715c5) |
| 391 | expired | [`0x435502…`](https://lasna.reactscan.net/tx/0x4355025cbc300514104ec600b5c87218f2c3f8ae276c9bdf76ebc840f89715c5) | [`0xfee0ae…`](https://sepolia.basescan.org/tx/0xfee0ae68b69bc46528f397d4701d9edca838c7afb64ca74ecdf5d4c7b4d7321c) | — | — | [`0xef3aac…`](https://lasna.reactscan.net/tx/0xef3aac7ceb523f6004a0d850a97da8f17d9660ad859ab97516a6051ef72d8d5a) |
| 392 | expired | [`0xef3aac…`](https://lasna.reactscan.net/tx/0xef3aac7ceb523f6004a0d850a97da8f17d9660ad859ab97516a6051ef72d8d5a) | [`0x0dd994…`](https://sepolia.basescan.org/tx/0x0dd99453730150bf003c3c2e5a762237f9172b6ee0fed77ccd7eae16fd5b348b) | — | — | [`0x9e9fe9…`](https://lasna.reactscan.net/tx/0x9e9fe95bdd747bde84fb543894c27e1e9051792d072d950bd052ec6e8bdbe211) |
| 393 | expired | [`0x9e9fe9…`](https://lasna.reactscan.net/tx/0x9e9fe95bdd747bde84fb543894c27e1e9051792d072d950bd052ec6e8bdbe211) | [`0xf08f19…`](https://sepolia.basescan.org/tx/0xf08f19152df5135ecf32f07a4b338015a9f090c01a7f719ff1557dcc23095484) | — | — | [`0x62ee89…`](https://lasna.reactscan.net/tx/0x62ee8971e0937a9e498e8e46c82bc0bc66db7c060d599a58a08cbc1115a88201) |
| 394 | expired | [`0x62ee89…`](https://lasna.reactscan.net/tx/0x62ee8971e0937a9e498e8e46c82bc0bc66db7c060d599a58a08cbc1115a88201) | [`0xf45e9d…`](https://sepolia.basescan.org/tx/0xf45e9dc3ed4aa7118e94597355aee4de0b5c369af3aa4aae0f77204dbee049db) | — | — | [`0x672316…`](https://lasna.reactscan.net/tx/0x672316d1d80d2162c71e87e300722c21776612a1827588eacdaa131b76da2739) |
| 395 | expired | [`0x672316…`](https://lasna.reactscan.net/tx/0x672316d1d80d2162c71e87e300722c21776612a1827588eacdaa131b76da2739) | [`0x7bafaf…`](https://sepolia.basescan.org/tx/0x7bafafa03ae83f3de91879ef09163c88431540005c1044908433baa68e21679c) | — | — | [`0x7087fe…`](https://lasna.reactscan.net/tx/0x7087fe9d9c63a3cfd36aead63cf818730029b35907dca843ec538b95f6dd7b10) |
| 396 | expired | [`0x7087fe…`](https://lasna.reactscan.net/tx/0x7087fe9d9c63a3cfd36aead63cf818730029b35907dca843ec538b95f6dd7b10) | [`0xdc1762…`](https://sepolia.basescan.org/tx/0xdc176254110e5113ba8c85332a3d7598dd8d40848f581e78ae1bfc3a05489e87) | — | — | [`0xc07eab…`](https://lasna.reactscan.net/tx/0xc07eab7bd1b868765c23c17d85d5738f376a5a6b25f6fe01a2d58d45eec2fd5f) |
| 397 | no_trade | [`0xc07eab…`](https://lasna.reactscan.net/tx/0xc07eab7bd1b868765c23c17d85d5738f376a5a6b25f6fe01a2d58d45eec2fd5f) | [`0x4a81f8…`](https://sepolia.basescan.org/tx/0x4a81f8816c44c6dc6da7c7c78198e42313567009c2ac33870b113f8d1d3799d8) | [`0xc57c68…`](https://sepolia.basescan.org/tx/0xc57c687373e13920cf24ae913a225670602685fddf4d7cbe38fc8537a66317e7) | [`0xfde710…`](https://lasna.reactscan.net/tx/0xfde710d83e7fa0f7cd7dbb1a0e8eb4ff87d4a67c45c1d9672b1daeefc017dd45) | [`0xfde710…`](https://lasna.reactscan.net/tx/0xfde710d83e7fa0f7cd7dbb1a0e8eb4ff87d4a67c45c1d9672b1daeefc017dd45) |
| 398 | no_trade | [`0x21d72b…`](https://lasna.reactscan.net/tx/0x21d72bd12df4527eae735a85b5b1c6e52bd2b70d5932e38bea8651477cf11aa3) | [`0x85d304…`](https://sepolia.basescan.org/tx/0x85d304930b8065d2de23110e995e6dc1fc70348a055cefa6b3a1b975ffa0c3d1) | [`0x01e6c8…`](https://sepolia.basescan.org/tx/0x01e6c8d2d7832ab29bb51490945df3620646c6719bc44a22a6f9dcaa0c57bb7f) | [`0xe97b51…`](https://lasna.reactscan.net/tx/0xe97b518e23ec0e728735232dba056664dfb380207ca4830d96c9e1fd329aa028) | [`0xe97b51…`](https://lasna.reactscan.net/tx/0xe97b518e23ec0e728735232dba056664dfb380207ca4830d96c9e1fd329aa028) |
| 399 | no_trade | [`0xa7e51d…`](https://lasna.reactscan.net/tx/0xa7e51d2370a50646cfd84fc31fe2d4464d8f5f74306c905bafd6c04928282387) | [`0x3af55f…`](https://sepolia.basescan.org/tx/0x3af55ff3c95018d3fd0ef0fab2acbc4f0c7b6e0391d56f01c3408f8e3c6c796a) | [`0x023a20…`](https://sepolia.basescan.org/tx/0x023a202e3eff489fb722cf238e596b15b26d7819ef211e2af762f19fcdf4e81a) | [`0xde68fe…`](https://lasna.reactscan.net/tx/0xde68fefc0862be2af9190906c6bec12e04dd232a4f322740be3277b3f3c7489a) | [`0xde68fe…`](https://lasna.reactscan.net/tx/0xde68fefc0862be2af9190906c6bec12e04dd232a4f322740be3277b3f3c7489a) |
| 400 | no_trade | [`0x918f5a…`](https://lasna.reactscan.net/tx/0x918f5aa67fec917b245d8d45d0173c90230420804fab309628c48cf9d644f0e8) | [`0x13f311…`](https://sepolia.basescan.org/tx/0x13f311bebd8982ab3bd64c0263d662a72a683eda6388ff0b45102867cf121eca) | [`0x9bdaf3…`](https://sepolia.basescan.org/tx/0x9bdaf3210964ad2b20101ac324e366791ba6a69a1173ec5479cacc2f368c7a24) | [`0x9e734b…`](https://lasna.reactscan.net/tx/0x9e734b6f3a317d638990b0d41526130650719337acf537d946740dad8e12eb0d) | [`0x9e734b…`](https://lasna.reactscan.net/tx/0x9e734b6f3a317d638990b0d41526130650719337acf537d946740dad8e12eb0d) |
| 401 | no_trade | [`0xb388c8…`](https://lasna.reactscan.net/tx/0xb388c8bec445aa821fe9baa40bb25865ad24a54a7327bf3449650d85b03e6ad6) | [`0x9cefa0…`](https://sepolia.basescan.org/tx/0x9cefa0c9837a1b0d7194789b95c15127c8efa3b4771210cdc4342d1969d11470) | [`0xc6881f…`](https://sepolia.basescan.org/tx/0xc6881f5ac724541bd6124888d782f5d40a22caf31c9475ca61652f8495b9b1e1) | [`0xeb621d…`](https://lasna.reactscan.net/tx/0xeb621da85ba4ef67e69faabf16c636b69833fb829dd05a29c985092ef2eebb6a) | [`0xeb621d…`](https://lasna.reactscan.net/tx/0xeb621da85ba4ef67e69faabf16c636b69833fb829dd05a29c985092ef2eebb6a) |
| 402 | no_trade | [`0x77a4ae…`](https://lasna.reactscan.net/tx/0x77a4aece790ea4b5cc1ba297f2b33c9807d00f07f9bd9cdc79e4c0262c47ac73) | [`0xccc627…`](https://sepolia.basescan.org/tx/0xccc627cba0835012bae3f5dc6caea61329fdd6ee24980675683c993a10742e22) | [`0x2643f6…`](https://sepolia.basescan.org/tx/0x2643f63ceff70d4be1c7bed5f6c225ebce42154489a751cb7b9e00c91ed23478) | [`0x175b89…`](https://lasna.reactscan.net/tx/0x175b899a90ae422eabc2b3962edde3a392d7bbd473f306ee38aba7801d8e2258) | [`0x175b89…`](https://lasna.reactscan.net/tx/0x175b899a90ae422eabc2b3962edde3a392d7bbd473f306ee38aba7801d8e2258) |
| 403 | no_trade | [`0xb38aa5…`](https://lasna.reactscan.net/tx/0xb38aa51aaaa1638cea765490c740fcd223b4d6ef979a49d0eb903d5919221ae6) | [`0x4bee6f…`](https://sepolia.basescan.org/tx/0x4bee6f7b33e59e5cad94461257a8e223328c29bc0a8ee6a8ba33843976333303) | [`0x60348d…`](https://sepolia.basescan.org/tx/0x60348de00d1f7bbf0dbb72dc5dd9a3ea75770442846fa7715f1f4001d993b792) | [`0xdd8e5a…`](https://lasna.reactscan.net/tx/0xdd8e5abc4414448f477b7da1e9fdccb1b48413c47b31aaf156f9c4a0cdbe199d) | [`0xdd8e5a…`](https://lasna.reactscan.net/tx/0xdd8e5abc4414448f477b7da1e9fdccb1b48413c47b31aaf156f9c4a0cdbe199d) |
| 404 | no_trade | [`0x28538f…`](https://lasna.reactscan.net/tx/0x28538fcc8dc2924b6c28719bd0523f317228ef063cfaeef92c0d37f34a6b4bf5) | [`0xd5ef29…`](https://sepolia.basescan.org/tx/0xd5ef2979407c4691a0b11eb3cf8c1246846915875d864a540339f26bbf830ea6) | [`0x529302…`](https://sepolia.basescan.org/tx/0x529302d2192af40c29273cfeec2421233cf2cde4dc8ca743516e01c2885dc636) | [`0xbbe2da…`](https://lasna.reactscan.net/tx/0xbbe2da965f2557491c52c8a0286b60fbc335241803523d96a84918dccfff0a7f) | [`0xbbe2da…`](https://lasna.reactscan.net/tx/0xbbe2da965f2557491c52c8a0286b60fbc335241803523d96a84918dccfff0a7f) |
| 405 | no_trade | [`0x96d936…`](https://lasna.reactscan.net/tx/0x96d936c5c6ed9f20721b6a5dbbb2899fa7ea0e82292aa86a2fb7701ffec1bbca) | [`0x6bcdbe…`](https://sepolia.basescan.org/tx/0x6bcdbecd99aa2398bee8ff6e8447a2b361cea70a48502974437eb55b65d983a4) | [`0x606e9b…`](https://sepolia.basescan.org/tx/0x606e9b133ffa079128793fbb48677baca34d5ed8e22a03af8a73b829e4f7135c) | [`0x175885…`](https://lasna.reactscan.net/tx/0x175885d809ccfd99a572877bfbd5c7655e5732b7b2db4b9f008d9103190c1ea7) | [`0x175885…`](https://lasna.reactscan.net/tx/0x175885d809ccfd99a572877bfbd5c7655e5732b7b2db4b9f008d9103190c1ea7) |
| 406 | expired | [`0x991953…`](https://lasna.reactscan.net/tx/0x9919537fe60b0e7463a1eb41e7e8ef3e2bc118e181dd556d3fb3ab96c1b18b78) | [`0x85c050…`](https://sepolia.basescan.org/tx/0x85c05055cc8271ad9bffd2e227bc82638a0326bd4121e0143c98ec6ed28b67eb) | — | — | [`0x9ae12c…`](https://lasna.reactscan.net/tx/0x9ae12cbdbaf2eb0e24693d3ebe0b8dd3213c82999c9162ba0e52c704f8a29159) |
| 407 | no_trade | [`0x9ae12c…`](https://lasna.reactscan.net/tx/0x9ae12cbdbaf2eb0e24693d3ebe0b8dd3213c82999c9162ba0e52c704f8a29159) | [`0xc566ab…`](https://sepolia.basescan.org/tx/0xc566abded2c088f80a22ccb924324f0dcb5d7be43b4223c3d02951ab14687c20) | [`0x23570d…`](https://sepolia.basescan.org/tx/0x23570df89878712c6ab122898313945e0f781e96f085cd05ec04c29131ab9dbd) | [`0x06fe9d…`](https://lasna.reactscan.net/tx/0x06fe9dad7d68f052c070951870d20847545bd4d8e79f8e6977e5ba9f0da2dbdd) | [`0x06fe9d…`](https://lasna.reactscan.net/tx/0x06fe9dad7d68f052c070951870d20847545bd4d8e79f8e6977e5ba9f0da2dbdd) |
| 408 | no_trade | [`0x791ed7…`](https://lasna.reactscan.net/tx/0x791ed703b59b62924da36d51a9200c4bfa8a006f71f1552ca66e4f7e9df8f243) | [`0xf4649d…`](https://sepolia.basescan.org/tx/0xf4649d8d55e6ee7df8934aecc9b942d755ec4ef8ad62133907de14e83ed1cab6) | [`0xed84fc…`](https://sepolia.basescan.org/tx/0xed84fc91d241746521bd2fc8bc56eb349503fb9b7a1eeae06f18ce8dd05af97b) | [`0x979010…`](https://lasna.reactscan.net/tx/0x97901003d3dcc18957b911c5e06ccd111470a1a8c7df8fa677331f27af5670e8) | [`0x979010…`](https://lasna.reactscan.net/tx/0x97901003d3dcc18957b911c5e06ccd111470a1a8c7df8fa677331f27af5670e8) |
| 409 | no_trade | [`0xe423ad…`](https://lasna.reactscan.net/tx/0xe423ad2d0aa146af7fd2109a58bfc4da57f50bef33bc9b73b404a48ba121ab32) | [`0x1e56f1…`](https://sepolia.basescan.org/tx/0x1e56f1ac5205f480b3b779bf3dc11d0130a5aeecc67137bd22c7b5074aea0f56) | [`0x04415f…`](https://sepolia.basescan.org/tx/0x04415face1e78845ed111b237eb4da2d7a6ce1d231086a5ece94bb7fe49cd7a7) | [`0xaff201…`](https://lasna.reactscan.net/tx/0xaff201e9907cac706f755695ef17deafbaf1354ed68adfc0ef5d5d33a89007db) | [`0xaff201…`](https://lasna.reactscan.net/tx/0xaff201e9907cac706f755695ef17deafbaf1354ed68adfc0ef5d5d33a89007db) |
| 410 | no_trade | [`0xad6958…`](https://lasna.reactscan.net/tx/0xad69588911980430c275245dacf87a922eef751d940606c974274895efa8ea6c) | [`0x0f29f4…`](https://sepolia.basescan.org/tx/0x0f29f4e3990079c7323dbee446fed785a94efc10376a4b1d560c08cf1fc52c7b) | [`0x43d70c…`](https://sepolia.basescan.org/tx/0x43d70c216174df33e1e4e68fc4a25d8d1a90e2ec1bef84f6040ec7dc26f2dd9e) | [`0xb694e2…`](https://lasna.reactscan.net/tx/0xb694e2ba68998df079be41474cf7489f4f62e494e38abc38374efca2e75b0122) | [`0xb694e2…`](https://lasna.reactscan.net/tx/0xb694e2ba68998df079be41474cf7489f4f62e494e38abc38374efca2e75b0122) |
| 411 | no_trade | [`0x223922…`](https://lasna.reactscan.net/tx/0x223922f7a7775ddc8a54bda65c0bb450b6352d8987684dd2a46345533d0f6069) | [`0x315a32…`](https://sepolia.basescan.org/tx/0x315a32918f5a177b8b16f761e33e98f1d24bef10b7636d7a9211c29c80e908e9) | [`0x241d24…`](https://sepolia.basescan.org/tx/0x241d246515545964b696b671b824394f5ab296fcb13872a191e6f74641b7eb88) | [`0x6ef83e…`](https://lasna.reactscan.net/tx/0x6ef83e4d056b91c1f5e33d6b6789180aa13a8a3d19adf01972f31db281574340) | [`0x6ef83e…`](https://lasna.reactscan.net/tx/0x6ef83e4d056b91c1f5e33d6b6789180aa13a8a3d19adf01972f31db281574340) |
| 412 | rebalanced | [`0xc81ecd…`](https://lasna.reactscan.net/tx/0xc81ecdff1b1217cd042ccd622fb9aed136719d5625bd47c77e7fb1899441c123) | [`0x2920ce…`](https://sepolia.basescan.org/tx/0x2920ce50f97bfd4a308c3a94f7fb425da058b01d8367c45c272d15018762693e) | [`0x44c2f6…`](https://sepolia.basescan.org/tx/0x44c2f6f1df53a1a0f5e6ce7a6ddc5c6a341e3cbb38de289e25b458dd8b3e292e) | [`0x21dd99…`](https://lasna.reactscan.net/tx/0x21dd996138b8c19b88a1a0e31413f9fbecdbe76e8a25f84b47b1df87c88341fe) | [`0xd6b3d5…`](https://sepolia.basescan.org/tx/0xd6b3d562c00889ec0500c030cf55ea8e906e659f45cad17faca220e725682781) |
| 413 | expired | [`0xda3987…`](https://lasna.reactscan.net/tx/0xda3987b80bf1175584cfbca74aa157ddde8dfd2cc2b10e5caef96efbf15d6e60) | [`0x2affe7…`](https://sepolia.basescan.org/tx/0x2affe72b581297bbbf1a3ecf7878e462bac0813a446c2838dcda7d24df7bbd6b) | — | — | [`0x20a586…`](https://lasna.reactscan.net/tx/0x20a586d4e60d58c699aa0bd91ef60ab00bbbff029bd7025471fbdb7d4ddd2999) |
| 414 | expired | [`0x20a586…`](https://lasna.reactscan.net/tx/0x20a586d4e60d58c699aa0bd91ef60ab00bbbff029bd7025471fbdb7d4ddd2999) | [`0x18b0aa…`](https://sepolia.basescan.org/tx/0x18b0aa8b85d7fd068075e7147a01084bd889e6926c64132a7a86548c843effb8) | — | — | [`0x3cfdb3…`](https://lasna.reactscan.net/tx/0x3cfdb38bd7d287f4450bfac257d3419be147aa597edda4d8a711c18d0357495a) |
| 415 | expired | [`0x3cfdb3…`](https://lasna.reactscan.net/tx/0x3cfdb38bd7d287f4450bfac257d3419be147aa597edda4d8a711c18d0357495a) | [`0x434d29…`](https://sepolia.basescan.org/tx/0x434d29d797853e377c76757637c359fc1134e7b49e290ec28b80141ec5520085) | — | — | [`0x5d21d8…`](https://lasna.reactscan.net/tx/0x5d21d8d794247ee4cc4c3bc8f798fd8c6394d147d7a083d9775497bc4dd1a938) |
| 416 | expired | [`0x5d21d8…`](https://lasna.reactscan.net/tx/0x5d21d8d794247ee4cc4c3bc8f798fd8c6394d147d7a083d9775497bc4dd1a938) | [`0x77f1c4…`](https://sepolia.basescan.org/tx/0x77f1c47db9893b38a6db8ec3a05ae1490c179bb8578c7381760734b7b7cdb7e8) | — | — | [`0x25db56…`](https://lasna.reactscan.net/tx/0x25db56e45f25f53252563a3ee54a465261aef84c68e786da125695db7036123e) |
| 417 | no_trade | [`0x25db56…`](https://lasna.reactscan.net/tx/0x25db56e45f25f53252563a3ee54a465261aef84c68e786da125695db7036123e) | [`0xe68158…`](https://sepolia.basescan.org/tx/0xe681581dda05b6d7028654b36b8f6127d6d0507848be5b8e3da19ca8f56ebdaa) | [`0x6c7171…`](https://sepolia.basescan.org/tx/0x6c7171cde3a289c63cd8c13f983eaf7f571d9859ea63512cdc89210118412bc0) | [`0x78120c…`](https://lasna.reactscan.net/tx/0x78120c7b9d20a675362144534e1493d4e54fa11ae1b2b6c0807fbd39d695c818) | [`0x78120c…`](https://lasna.reactscan.net/tx/0x78120c7b9d20a675362144534e1493d4e54fa11ae1b2b6c0807fbd39d695c818) |
| 418 | no_trade | [`0xc10f25…`](https://lasna.reactscan.net/tx/0xc10f25b1ee74eb7530e3c8319dcd348f1c3620851a708a06b9bcded43f852334) | [`0xd131d1…`](https://sepolia.basescan.org/tx/0xd131d188672e9ccc503134a142265a5aa430ec6f58410196eedb951e935951c6) | [`0xae8360…`](https://sepolia.basescan.org/tx/0xae83607ab3fcd05174d98a089cb1ed476228e1d53df695791f4315b7b43cafcb) | [`0xe0864c…`](https://lasna.reactscan.net/tx/0xe0864c626adbe730266f880229e74099b291ef9a59e790622bfae203fb3323da) | [`0xe0864c…`](https://lasna.reactscan.net/tx/0xe0864c626adbe730266f880229e74099b291ef9a59e790622bfae203fb3323da) |
| 419 | rebalanced | [`0x0f1ca3…`](https://lasna.reactscan.net/tx/0x0f1ca305a383a0238d09ecb47263db2ae630598b74e14048e7a6a2127fd6c2d1) | [`0x13d0ff…`](https://sepolia.basescan.org/tx/0x13d0ffd7e28de06ad667fb3d48cba717e9ec02ad625d6939c64b2b3c6b7bf0f0) | [`0x4250fc…`](https://sepolia.basescan.org/tx/0x4250fc506c78dfda335709a92afef41802e58797f980a337856f989a798c78b3) | [`0x598c28…`](https://lasna.reactscan.net/tx/0x598c28d60443c9a84f1215b891b598d8d51348c106f88794bdd0ccb050c257cd) | [`0x3e7b66…`](https://sepolia.basescan.org/tx/0x3e7b665708d5342a057cff21c2796555cc4b639a2743a403fd59a9786576fc3d) |
| 420 | no_trade | [`0xbb9745…`](https://lasna.reactscan.net/tx/0xbb9745b068119c95c6fe9fdc1d35fdf206c3fb92d3b736df64a0dd57e2648137) | [`0xf5738c…`](https://sepolia.basescan.org/tx/0xf5738c9cd2f1db9d88b0ff781b303f39134dc0d5bdeead32395f066bf23277e3) | [`0xb013ba…`](https://sepolia.basescan.org/tx/0xb013bac92dafa72715b6189e175f35d80291faba723e9c25e72a5521364e6ca2) | [`0xa19095…`](https://lasna.reactscan.net/tx/0xa19095d5dff828e7cffc666462655c42a3b9ee0c45714bb3936b61e5500cb5c7) | [`0xa19095…`](https://lasna.reactscan.net/tx/0xa19095d5dff828e7cffc666462655c42a3b9ee0c45714bb3936b61e5500cb5c7) |
| 421 | no_trade | [`0xb281fb…`](https://lasna.reactscan.net/tx/0xb281fbd5080fd9e522375c0d781c7c807ef922152c1ad81451768b18aaaaf6e6) | [`0x168716…`](https://sepolia.basescan.org/tx/0x16871655021a539c679a11fabc72ef0ef9b62c7312ffa7ac43d36e790c9db18a) | [`0x28b417…`](https://sepolia.basescan.org/tx/0x28b417bf2471b2f945c353488b18de1150bef488f65a2cef9e86385b93720ed8) | [`0xa27a42…`](https://lasna.reactscan.net/tx/0xa27a42604db293c12b1bb148aa2c351061f29a770d9142dcad13357bb1b9c108) | [`0xa27a42…`](https://lasna.reactscan.net/tx/0xa27a42604db293c12b1bb148aa2c351061f29a770d9142dcad13357bb1b9c108) |
| 422 | no_trade | [`0xe8a223…`](https://lasna.reactscan.net/tx/0xe8a223a3495cae0bad0b73bf80191be0f8713bd6d3a905261d8dd39cef814716) | [`0x25c94c…`](https://sepolia.basescan.org/tx/0x25c94ceb479ffefda04421aed1f557ed13de410b41d3c7e1e649ac33a042fde2) | [`0x16514a…`](https://sepolia.basescan.org/tx/0x16514a167e0d64259dcb017c56bf6c23b18395cd0476667ee77ebe745d2f5075) | [`0x2dfec1…`](https://lasna.reactscan.net/tx/0x2dfec19f83f925400b9aeaf571b5aad6c6714ba1701fa9dcdf7853901d446018) | [`0x2dfec1…`](https://lasna.reactscan.net/tx/0x2dfec19f83f925400b9aeaf571b5aad6c6714ba1701fa9dcdf7853901d446018) |
| 423 | no_trade | [`0xf2f548…`](https://lasna.reactscan.net/tx/0xf2f5489feaa8b6f23636d075d6868ef4b161233f925311fbd416e2b572390354) | [`0x70c044…`](https://sepolia.basescan.org/tx/0x70c0447247f8e9164c26bed9bc68371f31cf2d51ff91970f610b942fbff9faac) | [`0x1dfb07…`](https://sepolia.basescan.org/tx/0x1dfb072cd306ef02089cc9893eb82d7a0b096384a7b250e3bc105b3b3734d753) | [`0xf24696…`](https://lasna.reactscan.net/tx/0xf24696dd380af723f6223d5225c11035b56e3146b301321d5534eec700edb8e4) | [`0xf24696…`](https://lasna.reactscan.net/tx/0xf24696dd380af723f6223d5225c11035b56e3146b301321d5534eec700edb8e4) |
| 424 | no_trade | [`0x0ef977…`](https://lasna.reactscan.net/tx/0x0ef977927b9125414ad3866b9ab3dd6231755ada43d95f7c652a096b600bb960) | [`0x7b7ed0…`](https://sepolia.basescan.org/tx/0x7b7ed01a84f41f53abe3295da806dbea37252be1b40f10369a1f13b1f4d73824) | [`0x6f1884…`](https://sepolia.basescan.org/tx/0x6f1884d6598fc1003fafb8c901e07d11021aa4468be16481cd0336792fa8bdd0) | [`0xea0f9c…`](https://lasna.reactscan.net/tx/0xea0f9c989ad54d437f703ac677ccbc5ffa5ed08c5d264906e39a3e0403c0002f) | [`0xea0f9c…`](https://lasna.reactscan.net/tx/0xea0f9c989ad54d437f703ac677ccbc5ffa5ed08c5d264906e39a3e0403c0002f) |
| 425 | no_trade | [`0x32ed8b…`](https://lasna.reactscan.net/tx/0x32ed8b221a0844b4fad39133dea5d294bda99c45ae074ed2f5937b236156419c) | [`0x3cd572…`](https://sepolia.basescan.org/tx/0x3cd572d5cb4080e9e53a108951467ec7c7ccf2f07889bca0061297788f0d8118) | [`0xb48c53…`](https://sepolia.basescan.org/tx/0xb48c53cf7439be94b07db27661b5775f4652ee6e1d5de3103d2bcf067e724646) | [`0xa46248…`](https://lasna.reactscan.net/tx/0xa46248d50dc9f412426e4e255850997df0bf0418eb6baf47f7d86f18b6678a63) | [`0xa46248…`](https://lasna.reactscan.net/tx/0xa46248d50dc9f412426e4e255850997df0bf0418eb6baf47f7d86f18b6678a63) |
| 426 | no_trade | [`0xb65c7b…`](https://lasna.reactscan.net/tx/0xb65c7b20f0885bd6b3a54e770e09780142c4288594e9939690bde6acd7e64491) | [`0x3a8023…`](https://sepolia.basescan.org/tx/0x3a8023f3656c076ef3df0fae3d2c6007aa68cddb4c60ab6bb4bd040f2b8a2361) | [`0x23f109…`](https://sepolia.basescan.org/tx/0x23f10942631a9fdb3a7a04b8c0709a7d01ab3e7bddb784d73e8e2bd578e29345) | [`0x14f1ee…`](https://lasna.reactscan.net/tx/0x14f1eeb7a8c61acb49eaecc642d1a50a04a19ae21b29f8b9bc35b548f492bcb2) | [`0x14f1ee…`](https://lasna.reactscan.net/tx/0x14f1eeb7a8c61acb49eaecc642d1a50a04a19ae21b29f8b9bc35b548f492bcb2) |
| 427 | no_trade | [`0x3a7a6e…`](https://lasna.reactscan.net/tx/0x3a7a6ef59c8f1d37636f048ce2334b36ebc3a77240db5e10eb63ac67c7889a35) | [`0x42effe…`](https://sepolia.basescan.org/tx/0x42effe7748aaa2aeac5c93c7d02d271f4c2d90d5c8028bf8ef8db5b1663a61f1) | [`0xbbc5e8…`](https://sepolia.basescan.org/tx/0xbbc5e8a61360f840a17f6f71c198fd0403b0fb6f560e6e4103bd87d079b1a6a7) | [`0x064d04…`](https://lasna.reactscan.net/tx/0x064d046451745062300488fec63d50f37c17476b5f2a6504cd796733b4b0949a) | [`0x064d04…`](https://lasna.reactscan.net/tx/0x064d046451745062300488fec63d50f37c17476b5f2a6504cd796733b4b0949a) |
| 428 | no_trade | [`0x27a627…`](https://lasna.reactscan.net/tx/0x27a627f056f225838b8f1c80b386a9be182480af83ac098eec091b8279a30a86) | [`0xcee6de…`](https://sepolia.basescan.org/tx/0xcee6dea2ae39372dd13bbec058d4e891526492bf600f66caf01ecb6d2783ab94) | [`0xdda61b…`](https://sepolia.basescan.org/tx/0xdda61bb1033c7fb968a659bc9666a3f84fc245fa8ebc000262fbde31b50d616d) | [`0x417178…`](https://lasna.reactscan.net/tx/0x417178e7861aa22e0894bf28dc05fbfd1c59cd86d9362e177756c7a63efce346) | [`0x417178…`](https://lasna.reactscan.net/tx/0x417178e7861aa22e0894bf28dc05fbfd1c59cd86d9362e177756c7a63efce346) |
| 429 | no_trade | [`0xcddbea…`](https://lasna.reactscan.net/tx/0xcddbea4333d86526812e0be434ccc26eb3ae0254227d751112f733e5f57ad2e3) | [`0x1bbfba…`](https://sepolia.basescan.org/tx/0x1bbfbad5b810a8d24e108784e49eff30a93d8dc0aaf541c7fccb249f2c4dcf0a) | [`0x759e0a…`](https://sepolia.basescan.org/tx/0x759e0ad3625eed838ea8bbb319607df28c2a78eebd947299a672fd36144626c9) | [`0xd6f27a…`](https://lasna.reactscan.net/tx/0xd6f27af00ecd6cf64d1a41141bfcb79628806ac9de50a5fa3cc0908c19d7ec88) | [`0xd6f27a…`](https://lasna.reactscan.net/tx/0xd6f27af00ecd6cf64d1a41141bfcb79628806ac9de50a5fa3cc0908c19d7ec88) |
| 430 | no_trade | [`0x9887ac…`](https://lasna.reactscan.net/tx/0x9887acfe33512e70dfc1ab0427bdd24205dc4f695a2301aa14bc19c60391f9a2) | [`0x53029f…`](https://sepolia.basescan.org/tx/0x53029fa10a26bf734baf627fd2bb8c5c6e1df32dcab73c04f89a06040b4795ce) | [`0x875097…`](https://sepolia.basescan.org/tx/0x8750979046a580564e226f9a1a6d93f90e6f66c5b1db66af33f6ebea3c7df246) | [`0x4f95f5…`](https://lasna.reactscan.net/tx/0x4f95f5d4014976168dca171666935ea09be56108d068f9bcec35b13f7b748a1c) | [`0x4f95f5…`](https://lasna.reactscan.net/tx/0x4f95f5d4014976168dca171666935ea09be56108d068f9bcec35b13f7b748a1c) |
| 431 | no_trade | [`0x4ce30c…`](https://lasna.reactscan.net/tx/0x4ce30cf9ebc324ac2399460e18ed99e9d7095dafaf1ad08333bf5bda31466c60) | [`0x67d58a…`](https://sepolia.basescan.org/tx/0x67d58a9c8c0d60b229f4c9adfd61cf50ccce8261ad643ef0ed62c9370d36fc71) | [`0x594eb3…`](https://sepolia.basescan.org/tx/0x594eb35a5f2f3d24008e2a97b59da32581590064f8ce531f4a7cc34eabdf87c2) | [`0xe1eb08…`](https://lasna.reactscan.net/tx/0xe1eb08d5cac60676b7157b40a06bddcfb8f0cc4f317f85efcbc2f222096dc8c8) | [`0xe1eb08…`](https://lasna.reactscan.net/tx/0xe1eb08d5cac60676b7157b40a06bddcfb8f0cc4f317f85efcbc2f222096dc8c8) |
| 432 | no_trade | [`0x2ae9c9…`](https://lasna.reactscan.net/tx/0x2ae9c9813617b66adc44931b67867633a328479061d1933d58bb5f0371b62f61) | [`0x1d40de…`](https://sepolia.basescan.org/tx/0x1d40deeefe026f8c8301cb40f5a9b9dcdc4cb64195ebd1aac6b920f1a0b6abb3) | [`0x2a1658…`](https://sepolia.basescan.org/tx/0x2a16585bd80d8875751a5151366bb61c0364cd8bf8d6cfe30951192b523a62df) | [`0xa7853a…`](https://lasna.reactscan.net/tx/0xa7853ad757a7a530b71e024c82a8ac5b52bcd42a7a2838d4fd06835a28175802) | [`0xa7853a…`](https://lasna.reactscan.net/tx/0xa7853ad757a7a530b71e024c82a8ac5b52bcd42a7a2838d4fd06835a28175802) |
| 433 | no_trade | [`0x81a03a…`](https://lasna.reactscan.net/tx/0x81a03a6ccd36089bee33572a745f27451d3fb71f82fa676fd61f4804220e5474) | [`0xf9233c…`](https://sepolia.basescan.org/tx/0xf9233c9502123c23916b45354c945817c55aa05fb8e187633846ab92c40b34c5) | [`0x02d73f…`](https://sepolia.basescan.org/tx/0x02d73f0d85003d50a81f3053acb2115bc3f2cfb2381e0e4130c07c0cbc77d283) | [`0xec577f…`](https://lasna.reactscan.net/tx/0xec577fd25e7637590e20ba05722b725f2b671272c25da79bf177eae49f6f8a16) | [`0xec577f…`](https://lasna.reactscan.net/tx/0xec577fd25e7637590e20ba05722b725f2b671272c25da79bf177eae49f6f8a16) |
| 434 | no_trade | [`0x788c07…`](https://lasna.reactscan.net/tx/0x788c0791552eefdbe6c97eec9dc8c2d790017ca3e046b6345385e30009275f91) | [`0xa7202e…`](https://sepolia.basescan.org/tx/0xa7202e81ea3b7a9b803d7dafc3af2f91395f09f30111ef4f3935f766508c2cd0) | [`0x83ed46…`](https://sepolia.basescan.org/tx/0x83ed46cf3e70ca79524f574de4425bea10e67688aab2ec2bbc2f90b9cc6f4706) | [`0x2c171c…`](https://lasna.reactscan.net/tx/0x2c171cf5d017033073383891ef996b2dd377e553dc16edb6c68bac62db17f0b6) | [`0x2c171c…`](https://lasna.reactscan.net/tx/0x2c171cf5d017033073383891ef996b2dd377e553dc16edb6c68bac62db17f0b6) |
| 435 | no_trade | [`0xba22da…`](https://lasna.reactscan.net/tx/0xba22dae5c79edff70f72d4644c153eab5a64bdc018bd33490a029f331909bc93) | [`0xac7605…`](https://sepolia.basescan.org/tx/0xac7605fb7c46097443a34d9c4a1ec86570a7248c084ec21142928225ca88dcbd) | [`0xa754a5…`](https://sepolia.basescan.org/tx/0xa754a5e0a8df0781a7fce52450b2d000a061e95c34de0194ca1ad45398035282) | [`0x58b1b7…`](https://lasna.reactscan.net/tx/0x58b1b7899961442d705bde45e2fb95b68d4fd505aca413561cd1a2088f5bd6db) | [`0x58b1b7…`](https://lasna.reactscan.net/tx/0x58b1b7899961442d705bde45e2fb95b68d4fd505aca413561cd1a2088f5bd6db) |
| 436 | no_trade | [`0x3d0d9a…`](https://lasna.reactscan.net/tx/0x3d0d9acbc3044ba2b72bfb0390c010fdabcc1131eaf7311bf32aec0082c6d807) | [`0x006134…`](https://sepolia.basescan.org/tx/0x00613436df67cbdf9832705b035f6ca37ce20f1ce23057a16d74f566851133f3) | [`0x1767da…`](https://sepolia.basescan.org/tx/0x1767daeee31b55c1f47991106079465e5332e7a7c9b98b49002ef324c5cf6d28) | [`0x4b16dc…`](https://lasna.reactscan.net/tx/0x4b16dc947af8190575b93eeaf9628ea3f50f316a0612d3d80cb4c21ae267474b) | [`0x4b16dc…`](https://lasna.reactscan.net/tx/0x4b16dc947af8190575b93eeaf9628ea3f50f316a0612d3d80cb4c21ae267474b) |
| 437 | no_trade | [`0x1a469c…`](https://lasna.reactscan.net/tx/0x1a469cb65811a5b8a5ee86568bacb2a951f34bb1157ef0bc62f976a0c5174f67) | [`0x6eab1e…`](https://sepolia.basescan.org/tx/0x6eab1eed19888c58276edc2bf3a2df70fbe1029a955abd7e16a73e6a00fc94f3) | [`0xa4d321…`](https://sepolia.basescan.org/tx/0xa4d3217b5f350a86c6e58d8daf2bccec14a8054f16585bcc740b9f1b14007911) | [`0xa0b5c5…`](https://lasna.reactscan.net/tx/0xa0b5c5e17bef97d210510f8e896a828628b04a788cb4585ec742bd3e97033584) | [`0xa0b5c5…`](https://lasna.reactscan.net/tx/0xa0b5c5e17bef97d210510f8e896a828628b04a788cb4585ec742bd3e97033584) |
| 438 | no_trade | [`0xd99f2c…`](https://lasna.reactscan.net/tx/0xd99f2cd1f16d833422123380ee263205de02ede028eea08dcad0ac0ed5ddcfff) | [`0x1feecb…`](https://sepolia.basescan.org/tx/0x1feecbe57ccc9deae8193efac383078f01ef039c4cf36f50bc9a87d195166c2f) | [`0x28f215…`](https://sepolia.basescan.org/tx/0x28f215de9caf900d0f2876ff0c8fbbddef90a25d6d652e9452def2e6f1ce21ab) | [`0xb68d64…`](https://lasna.reactscan.net/tx/0xb68d641570d027c7d41b763f0754348591f68f074938867b16c918044b3a348e) | [`0xb68d64…`](https://lasna.reactscan.net/tx/0xb68d641570d027c7d41b763f0754348591f68f074938867b16c918044b3a348e) |
| 439 | no_trade | [`0xbbedb5…`](https://lasna.reactscan.net/tx/0xbbedb57813ee6c95a1dd9bdc38e2f7c794332eddee6eab0e33110f025d13cdcd) | [`0x9b9ab5…`](https://sepolia.basescan.org/tx/0x9b9ab599fd7aed9d78556637e3364d8be39e1d318e0e6c52eface1760bb2e266) | [`0xb526a9…`](https://sepolia.basescan.org/tx/0xb526a9886fb6deec1293b54ae3cd0ac50f79bae104cd1161c6818f09ae65d499) | [`0x492aaf…`](https://lasna.reactscan.net/tx/0x492aaf892a1bb8ec4073b56cf9a943ea1fbe5b9fb47de380b57f72d65eb4aac7) | [`0x492aaf…`](https://lasna.reactscan.net/tx/0x492aaf892a1bb8ec4073b56cf9a943ea1fbe5b9fb47de380b57f72d65eb4aac7) |
| 440 | no_trade | [`0x9edba8…`](https://lasna.reactscan.net/tx/0x9edba8033fdedc1f52ba6729dc91785d2f1d8aeef28e2ff452c6dbc4558ba5d3) | [`0x471d5e…`](https://sepolia.basescan.org/tx/0x471d5ef6cf4158e980b08d7d3c3ce0a4ccf89e7a9a9b9babb576e4b4b623706a) | [`0x8cae20…`](https://sepolia.basescan.org/tx/0x8cae205c2795201cda880d57eb8af37a040d2f62c57aad891c1efe9d5353da73) | [`0x3ced8b…`](https://lasna.reactscan.net/tx/0x3ced8b746a32e13f3c032d206b60e387fde1680e1260277023df417a8d6d3603) | [`0x3ced8b…`](https://lasna.reactscan.net/tx/0x3ced8b746a32e13f3c032d206b60e387fde1680e1260277023df417a8d6d3603) |
| 441 | no_trade | [`0xe69301…`](https://lasna.reactscan.net/tx/0xe69301061de54917b598296f24c5b2400786e5130ccc04b942ba6e98c8e010bb) | [`0x757c36…`](https://sepolia.basescan.org/tx/0x757c36c19770dc9a18afe0d0c81d3b432765384d20d3430c28ff55d92ab2b99d) | [`0x857c08…`](https://sepolia.basescan.org/tx/0x857c085f661eb7e6b467c98005d564f05c914769d91c6ade8ee20d6420e9b792) | [`0xbfe53f…`](https://lasna.reactscan.net/tx/0xbfe53f42f8841d15ddf990128dafdd690eb89c0235285d4b0f3691af52c5caa1) | [`0xbfe53f…`](https://lasna.reactscan.net/tx/0xbfe53f42f8841d15ddf990128dafdd690eb89c0235285d4b0f3691af52c5caa1) |
| 442 | no_trade | [`0x7af7a8…`](https://lasna.reactscan.net/tx/0x7af7a893f5252dd4433893fd635b59a93c4622de116a2b539c59fe73860d49e5) | [`0xf14edf…`](https://sepolia.basescan.org/tx/0xf14edf88ad769b251b31e87cca8beee4e4833dea7e2ba51514f01426b095651a) | [`0x44f537…`](https://sepolia.basescan.org/tx/0x44f5374e601f7fc82c20e652d28df9d7c581da6d23c1c14cd1fb8c047487768c) | [`0x03cd15…`](https://lasna.reactscan.net/tx/0x03cd150ee6bfd6a0cd1c75459210f55ef6b2f1d8cd1939b8326f02b287fb6b4e) | [`0x03cd15…`](https://lasna.reactscan.net/tx/0x03cd150ee6bfd6a0cd1c75459210f55ef6b2f1d8cd1939b8326f02b287fb6b4e) |
| 443 | no_trade | [`0xed1cb2…`](https://lasna.reactscan.net/tx/0xed1cb2d08b885df319531df000272b7c585ee5e9289a7ca11bbc3082e6762a90) | [`0xc07ec4…`](https://sepolia.basescan.org/tx/0xc07ec48b958d60ff9d6ddb61aa61ecc712c78344a9c60f04771227c127d583e2) | [`0x25fcb9…`](https://sepolia.basescan.org/tx/0x25fcb9985622422b06895605aaee674f2a72b05ec50fbb6cad0976e7a7a0277d) | [`0x6d859b…`](https://lasna.reactscan.net/tx/0x6d859b3c196221c91e5b7287dc026e922e2c1404e059d5ef71daa9e69e30a95f) | [`0x6d859b…`](https://lasna.reactscan.net/tx/0x6d859b3c196221c91e5b7287dc026e922e2c1404e059d5ef71daa9e69e30a95f) |
| 444 | no_trade | [`0xbf0d88…`](https://lasna.reactscan.net/tx/0xbf0d88248b061ae8c2b163bcee55feef29b3e58f2a7d5171b06a586406207c0d) | [`0xe9113c…`](https://sepolia.basescan.org/tx/0xe9113ccdbdc591699b99286d8794e874a5d27cb4ab869f6cc7773c2d7b9f1657) | [`0x903d44…`](https://sepolia.basescan.org/tx/0x903d44f5f790246ecfbeaa1af7c7337ced0eeb958d150df20c959f5746c77edf) | [`0xdb670e…`](https://lasna.reactscan.net/tx/0xdb670eaa5802d6ed7373c566046ccb8d87cac05b0c90668bcb4b1e6a0dc2bdf5) | [`0xdb670e…`](https://lasna.reactscan.net/tx/0xdb670eaa5802d6ed7373c566046ccb8d87cac05b0c90668bcb4b1e6a0dc2bdf5) |
| 445 | no_trade | [`0xee2374…`](https://lasna.reactscan.net/tx/0xee23746a6a405823891b51d78bfda17b1e8cd67958cc821c57597df10439f5a8) | [`0x4ecb19…`](https://sepolia.basescan.org/tx/0x4ecb19c4b8cf95cde380cc1f844ffd5a866493c87d6f082558c09a8329ba025f) | [`0xfa869a…`](https://sepolia.basescan.org/tx/0xfa869a0bd6c3c362009ac70edeadf3329103d323ba8d46841c9da555ab906ce1) | [`0x63190b…`](https://lasna.reactscan.net/tx/0x63190bbef16af6be978656b703ebf2d85571e11036b1ab9c9ea6c64d76644bd8) | [`0x63190b…`](https://lasna.reactscan.net/tx/0x63190bbef16af6be978656b703ebf2d85571e11036b1ab9c9ea6c64d76644bd8) |
| 446 | no_trade | [`0xc8f055…`](https://lasna.reactscan.net/tx/0xc8f05578a4679ae758165d5ee6a72a24390c750079cbfc227c99186a27f4f76f) | [`0xd5bf1b…`](https://sepolia.basescan.org/tx/0xd5bf1bcd03f5592c79648795d84d160180006b99cff356f1d0bf5b3cb2fc1eac) | [`0xd7ea0c…`](https://sepolia.basescan.org/tx/0xd7ea0c49b35c066fb51160b831ba642cccee1742f3dcb64b0bd53c6b251b0448) | [`0x91e658…`](https://lasna.reactscan.net/tx/0x91e658d6ff6c2a8364eeab3d1012fbb7c8da04001d9a59a95a7a24a8cd777280) | [`0x91e658…`](https://lasna.reactscan.net/tx/0x91e658d6ff6c2a8364eeab3d1012fbb7c8da04001d9a59a95a7a24a8cd777280) |
| 447 | no_trade | [`0x7324a8…`](https://lasna.reactscan.net/tx/0x7324a86dca24f6d55d405d72842b415379f969702efb2ae50df4325418463b89) | [`0xf564e9…`](https://sepolia.basescan.org/tx/0xf564e96ba9262da3f45bc7c18686c9f3362af2946d5a837152a3bf3dab9fbd12) | [`0x433111…`](https://sepolia.basescan.org/tx/0x433111bb161a99605227a0d2a54ab60ad89cbfa9105dbfc9c8ef6a31356b8a5b) | [`0xd6c723…`](https://lasna.reactscan.net/tx/0xd6c723a5dbf24f511179bf0d3fcb8169c56223109bc8d267cb38f13a3f9d55fe) | [`0xd6c723…`](https://lasna.reactscan.net/tx/0xd6c723a5dbf24f511179bf0d3fcb8169c56223109bc8d267cb38f13a3f9d55fe) |
| 448 | no_trade | [`0xabe818…`](https://lasna.reactscan.net/tx/0xabe818ac23210bf39d24ef17595df1cc299c27027f24cd03afd72dc5e8f4d83e) | [`0xd204b6…`](https://sepolia.basescan.org/tx/0xd204b6fef7621126928103b2a44997f7872426326a5145e9903f29d40637d9b5) | [`0xd90d19…`](https://sepolia.basescan.org/tx/0xd90d19e5877e7d4e11c252928b4d6d6ffb229463655a62e8eae2f66ffeaa4328) | [`0x653e08…`](https://lasna.reactscan.net/tx/0x653e08b160258e6999deececc93c71c56b4b0b4ad1400cdb9089e00fa3634e16) | [`0x653e08…`](https://lasna.reactscan.net/tx/0x653e08b160258e6999deececc93c71c56b4b0b4ad1400cdb9089e00fa3634e16) |
| 449 | no_trade | [`0x3f0664…`](https://lasna.reactscan.net/tx/0x3f0664b8f1ce7c3af8cc73f060a04df87055fa94315b80a507c2a2343a05ab71) | [`0x851915…`](https://sepolia.basescan.org/tx/0x851915614c80a481bc93ca5c3ce8d17ef3e5576075231b46747620db3ae5b6cd) | [`0x373792…`](https://sepolia.basescan.org/tx/0x37379292a46429f3428404ed6bac287136329867854ee03043d71f847fc9c5d7) | [`0xb8732e…`](https://lasna.reactscan.net/tx/0xb8732ef0f65e08cc61e876e3974e020867920d7eb8d9e3dd860967fa59eb830e) | [`0xb8732e…`](https://lasna.reactscan.net/tx/0xb8732ef0f65e08cc61e876e3974e020867920d7eb8d9e3dd860967fa59eb830e) |
| 450 | expired | [`0x7e7744…`](https://lasna.reactscan.net/tx/0x7e774459de17472a9eb230a18fbfa76bea6333d2ed2679dab55ac1fc52b32b98) | [`0x673315…`](https://sepolia.basescan.org/tx/0x673315240aa6153b57bbb393fe754d5e235107d3dfb24a68936f9760b981bf18) | — | — | [`0x7fa30e…`](https://lasna.reactscan.net/tx/0x7fa30e9fe490d9e690c3a8323f790d8d0c718754f3e32c04965b4a1fe95847b2) |
| 451 | expired | [`0x7fa30e…`](https://lasna.reactscan.net/tx/0x7fa30e9fe490d9e690c3a8323f790d8d0c718754f3e32c04965b4a1fe95847b2) | [`0xa13eab…`](https://sepolia.basescan.org/tx/0xa13eab7076c028963572bc50833b1d1bab0f532b0f13c0c881a8fb9318e67ad3) | — | — | [`0x63970b…`](https://lasna.reactscan.net/tx/0x63970b41581da39faee0cd00c0f40068925fe1760250033c543e34bf783386e9) |
| 452 | expired | [`0x63970b…`](https://lasna.reactscan.net/tx/0x63970b41581da39faee0cd00c0f40068925fe1760250033c543e34bf783386e9) | [`0x61155a…`](https://sepolia.basescan.org/tx/0x61155a71d9b765eb22bfc4d51a7d7acef3fd15ced3f1793151eb8d431e06d8ff) | — | — | [`0x146927…`](https://lasna.reactscan.net/tx/0x146927824df75631676849d35aab4e820beb919bb4dd894a56934f4550e8f6bf) |
| 453 | expired | [`0x146927…`](https://lasna.reactscan.net/tx/0x146927824df75631676849d35aab4e820beb919bb4dd894a56934f4550e8f6bf) | [`0x091910…`](https://sepolia.basescan.org/tx/0x091910552212bcf8658dda585752ca544d2dd3910f2b89be986ddaace118b381) | — | — | [`0x675c11…`](https://lasna.reactscan.net/tx/0x675c11a3448072278d18845430b90498e1821f5a1310506ff9ae8525c3450bb7) |
| 454 | expired | [`0x675c11…`](https://lasna.reactscan.net/tx/0x675c11a3448072278d18845430b90498e1821f5a1310506ff9ae8525c3450bb7) | [`0xcb17c4…`](https://sepolia.basescan.org/tx/0xcb17c41cbf0f360eb4471ee0ed066d134f1a779fed71ed8488106bc90bb70acb) | — | — | [`0x2b1893…`](https://lasna.reactscan.net/tx/0x2b1893538e5d40b6a3adaef47a0b86eb61e3042595941add9cff80924392b8f9) |
| 455 | expired | [`0x2b1893…`](https://lasna.reactscan.net/tx/0x2b1893538e5d40b6a3adaef47a0b86eb61e3042595941add9cff80924392b8f9) | [`0xc850f0…`](https://sepolia.basescan.org/tx/0xc850f09084fa88aa25124a5a037c083d954e7fe90232cb4e63775ace9acb1783) | — | — | [`0xec0024…`](https://lasna.reactscan.net/tx/0xec00243ae7ddd25d87dd7a1b7dee5aab7c9be00de5a792707e0aa92a4a444326) |
| 456 | expired | [`0xec0024…`](https://lasna.reactscan.net/tx/0xec00243ae7ddd25d87dd7a1b7dee5aab7c9be00de5a792707e0aa92a4a444326) | [`0x842dff…`](https://sepolia.basescan.org/tx/0x842dffcdf0cd367932ea13d85801e0b8ab7289e500db6b61abbcc70cb83031b8) | — | — | [`0x432844…`](https://lasna.reactscan.net/tx/0x4328445e1c567955f1efcae41b458f88e0ed6dfac28e41881f8b0b7921802c73) |
| 457 | expired | [`0x432844…`](https://lasna.reactscan.net/tx/0x4328445e1c567955f1efcae41b458f88e0ed6dfac28e41881f8b0b7921802c73) | [`0x0ee78f…`](https://sepolia.basescan.org/tx/0x0ee78f316801439fe24869dd09955f18df3ea91d0eee87871fa85f9d2c7bb068) | — | — | [`0x441caa…`](https://lasna.reactscan.net/tx/0x441caa1c2ccdacd1b8634503fc05ea1c616c8d2cd2875727ccf29e9496a3369b) |
| 458 | expired | [`0x441caa…`](https://lasna.reactscan.net/tx/0x441caa1c2ccdacd1b8634503fc05ea1c616c8d2cd2875727ccf29e9496a3369b) | [`0x7ebf5b…`](https://sepolia.basescan.org/tx/0x7ebf5ba017d207fc61b11a28864487b8ae9b567b467e4b4053f214c0c389681a) | — | — | [`0x2a310a…`](https://lasna.reactscan.net/tx/0x2a310a7caa0df52755ee31dc63a3a0191018feaadccbcf1cc0c9d63b15186ce9) |
| 459 | expired | [`0x2a310a…`](https://lasna.reactscan.net/tx/0x2a310a7caa0df52755ee31dc63a3a0191018feaadccbcf1cc0c9d63b15186ce9) | [`0x72e4fb…`](https://sepolia.basescan.org/tx/0x72e4fb024c059959fd0e96056aa42f395845291b19f3b3b560563a9c916c3379) | — | — | [`0xde391b…`](https://lasna.reactscan.net/tx/0xde391b22665dd7fd0fef26ab9f1f8ac97b72f9d6ae86431ba67ab88d78325d47) |
| 460 | expired | [`0xde391b…`](https://lasna.reactscan.net/tx/0xde391b22665dd7fd0fef26ab9f1f8ac97b72f9d6ae86431ba67ab88d78325d47) | [`0xc66cb7…`](https://sepolia.basescan.org/tx/0xc66cb761cd2eee835562a96f6fa3bd6b3fc739b04126a1386b3dfefc91c7e577) | — | — | [`0x15c915…`](https://lasna.reactscan.net/tx/0x15c915ae02d678595e82a98b826451dea10db1dd26906c4c94ac120b8001dd8c) |
| 461 | expired | [`0x15c915…`](https://lasna.reactscan.net/tx/0x15c915ae02d678595e82a98b826451dea10db1dd26906c4c94ac120b8001dd8c) | [`0x8d2f79…`](https://sepolia.basescan.org/tx/0x8d2f7908728a713e1ad759f7f693de6ea9bc5d41f9a3c11ea50834f58bb7f25d) | — | — | [`0x62eb36…`](https://lasna.reactscan.net/tx/0x62eb363496417bca78061915a370c85cad1306b234c1fcd780401ac84d7f76fa) |
| 462 | expired | [`0x62eb36…`](https://lasna.reactscan.net/tx/0x62eb363496417bca78061915a370c85cad1306b234c1fcd780401ac84d7f76fa) | [`0x31a96c…`](https://sepolia.basescan.org/tx/0x31a96cccdec96ff9f5a925994fc5d9ef2cb30577a0168b5abb8c1c22779eff33) | — | — | [`0xd6f901…`](https://lasna.reactscan.net/tx/0xd6f901596bdde83cb05e86c7dfd88b3baecd5e5a79bee02d0e6954e00e8869b7) |
| 463 | expired | [`0xd6f901…`](https://lasna.reactscan.net/tx/0xd6f901596bdde83cb05e86c7dfd88b3baecd5e5a79bee02d0e6954e00e8869b7) | [`0x9a78de…`](https://sepolia.basescan.org/tx/0x9a78deb6f305957b941be64265c6f86fcd6c7ac7a38bf33a76f8acd8041b9ede) | — | — | [`0xee2ba5…`](https://lasna.reactscan.net/tx/0xee2ba53831ace3dc42bb7453ac2dff4bab3c0f18f4be94fb76c968f51be2ae3b) |
| 464 | expired | [`0xee2ba5…`](https://lasna.reactscan.net/tx/0xee2ba53831ace3dc42bb7453ac2dff4bab3c0f18f4be94fb76c968f51be2ae3b) | [`0x45e65d…`](https://sepolia.basescan.org/tx/0x45e65da49c9e7ba93050e9d3860a0e5c18bdbccd689d0823a9f3709a20e9c8ac) | — | — | [`0x8d810b…`](https://lasna.reactscan.net/tx/0x8d810bd3bf0dcc5b7507f5c76a02d5ab391b37380295327ff5c8ce3221d8e04e) |
| 465 | expired | [`0x8d810b…`](https://lasna.reactscan.net/tx/0x8d810bd3bf0dcc5b7507f5c76a02d5ab391b37380295327ff5c8ce3221d8e04e) | [`0x5957f0…`](https://sepolia.basescan.org/tx/0x5957f034e06f48d2b98e52c375c92cc879f9e472eb81c0b099b3ac1d14cff4d3) | — | — | [`0x5d2e9d…`](https://lasna.reactscan.net/tx/0x5d2e9dd4cb2135705aab56e73f5a9a7d52d984089814b75d361fda033d8cd68c) |
| 466 | expired | [`0x5d2e9d…`](https://lasna.reactscan.net/tx/0x5d2e9dd4cb2135705aab56e73f5a9a7d52d984089814b75d361fda033d8cd68c) | [`0x895b4c…`](https://sepolia.basescan.org/tx/0x895b4c103c3ec9e9e4a591ae756d9c872d9207ec39735ad4fd919d3ebc5fbe56) | — | — | [`0xb49022…`](https://lasna.reactscan.net/tx/0xb490220bd96dffb186c2b2a2ccc953210ed0ad9ccd0a3df07bfa2ab0fb7cc7b5) |
| 467 | expired | [`0xb49022…`](https://lasna.reactscan.net/tx/0xb490220bd96dffb186c2b2a2ccc953210ed0ad9ccd0a3df07bfa2ab0fb7cc7b5) | [`0xe4b49a…`](https://sepolia.basescan.org/tx/0xe4b49a2db64c7233a31a709477d764d9b79f019a246cba25e0fde5026d89d177) | — | — | [`0xe1f9c4…`](https://lasna.reactscan.net/tx/0xe1f9c4c210320c30c75220bc13d384cc23767dcd4b5005221c705ba13938795e) |
| 468 | expired | [`0xe1f9c4…`](https://lasna.reactscan.net/tx/0xe1f9c4c210320c30c75220bc13d384cc23767dcd4b5005221c705ba13938795e) | [`0x28a47d…`](https://sepolia.basescan.org/tx/0x28a47de8c49b75d1b688d25f0379b83459a5a5c5125981ed62164e894814d7dd) | — | — | [`0xac32c0…`](https://lasna.reactscan.net/tx/0xac32c0cd8997a55260d66289eb676ebe232a1e5bd1653e2f184211ffc14fa9b2) |
| 469 | expired | [`0xac32c0…`](https://lasna.reactscan.net/tx/0xac32c0cd8997a55260d66289eb676ebe232a1e5bd1653e2f184211ffc14fa9b2) | [`0xc38527…`](https://sepolia.basescan.org/tx/0xc38527b6f65c3949141492bc7d7bc9b56ba1cd03f45e9fb293701ed314718f12) | — | — | [`0x877dce…`](https://lasna.reactscan.net/tx/0x877dce94d98a0f15b0ebc6ee46ab66bc3b00a06711c33dcbc0f1636eed6b6140) |
| 470 | expired | [`0x877dce…`](https://lasna.reactscan.net/tx/0x877dce94d98a0f15b0ebc6ee46ab66bc3b00a06711c33dcbc0f1636eed6b6140) | [`0x8e1238…`](https://sepolia.basescan.org/tx/0x8e1238310e552d5dfa1c674e3bad18dfadbed74e0bf55b8747a2df923dcf7c88) | — | — | [`0x275fbe…`](https://lasna.reactscan.net/tx/0x275fbe6cbb64de526975b289abd6ba03dd490064e1f2f7559fbc6b40cb445fe5) |
| 471 | expired | [`0x275fbe…`](https://lasna.reactscan.net/tx/0x275fbe6cbb64de526975b289abd6ba03dd490064e1f2f7559fbc6b40cb445fe5) | [`0xb2cf91…`](https://sepolia.basescan.org/tx/0xb2cf91d809b86e1ecbc1e48e5476ddff71cd016da785b79b8886532ae9808e52) | — | — | [`0x364f12…`](https://lasna.reactscan.net/tx/0x364f12d1757954e8bbef95c2115f1ed1d8097ac503f2bf4e04b7894c54011898) |
| 472 | expired | [`0x364f12…`](https://lasna.reactscan.net/tx/0x364f12d1757954e8bbef95c2115f1ed1d8097ac503f2bf4e04b7894c54011898) | [`0xb833f5…`](https://sepolia.basescan.org/tx/0xb833f59ee493a45eab583972bd385c522897f2d733e8527224f2b604cdcd2c3f) | — | — | [`0xbe4e73…`](https://lasna.reactscan.net/tx/0xbe4e73348fbec593c103c5bea2c6d5ece6a34ed647c467b12aba7c1fb1d49172) |
| 473 | expired | [`0xbe4e73…`](https://lasna.reactscan.net/tx/0xbe4e73348fbec593c103c5bea2c6d5ece6a34ed647c467b12aba7c1fb1d49172) | [`0xe45044…`](https://sepolia.basescan.org/tx/0xe45044f64082084f68c190062ceaeba0736917cb447186dd1dd6d620fd1d57de) | — | — | [`0xcb95da…`](https://lasna.reactscan.net/tx/0xcb95da63e05e92a3e558b4ad3c22ad71fb1b547db66847e569845c241d9b650f) |
| 474 | expired | [`0xcb95da…`](https://lasna.reactscan.net/tx/0xcb95da63e05e92a3e558b4ad3c22ad71fb1b547db66847e569845c241d9b650f) | [`0x5b3a70…`](https://sepolia.basescan.org/tx/0x5b3a7000f233bbd4ab54a956862ad4c12e6afd7450d5ac6d543d7a6325424d0e) | — | — | [`0x245a68…`](https://lasna.reactscan.net/tx/0x245a682f6dcec47e3b6a6cb77494f27a4014c840d2d1c96c0cd94e161991a102) |
| 475 | expired | [`0x245a68…`](https://lasna.reactscan.net/tx/0x245a682f6dcec47e3b6a6cb77494f27a4014c840d2d1c96c0cd94e161991a102) | [`0x6b719b…`](https://sepolia.basescan.org/tx/0x6b719b17e4942f060a8b10fd3f2e4547cc995fb811e41e46068e46b93445250c) | — | — | [`0x951f75…`](https://lasna.reactscan.net/tx/0x951f75f56dd0d2fec8e10004badff8a0c6dace78cf2f6ce87fbf41070f307b29) |
| 476 | expired | [`0x951f75…`](https://lasna.reactscan.net/tx/0x951f75f56dd0d2fec8e10004badff8a0c6dace78cf2f6ce87fbf41070f307b29) | [`0x2cff6d…`](https://sepolia.basescan.org/tx/0x2cff6d8cac1eea0655051217de7b9f5fbb105b1362bab312d8941f0decf09888) | — | — | [`0x320480…`](https://lasna.reactscan.net/tx/0x320480bb312faea764fa34121165f7667fa960b20a41914b735d45db8f878b6d) |
| 477 | expired | [`0x320480…`](https://lasna.reactscan.net/tx/0x320480bb312faea764fa34121165f7667fa960b20a41914b735d45db8f878b6d) | [`0xef638e…`](https://sepolia.basescan.org/tx/0xef638e4a52f2f7717c98eb3d626bc46744f4f4db3f7eaa61b584dd1b577b6656) | — | — | [`0x61bbe5…`](https://lasna.reactscan.net/tx/0x61bbe51f93fc24b73f894cdcf733e04de027bc4a1750f58bf9172da2dde0a728) |
| 478 | expired | [`0x61bbe5…`](https://lasna.reactscan.net/tx/0x61bbe51f93fc24b73f894cdcf733e04de027bc4a1750f58bf9172da2dde0a728) | [`0x7791b6…`](https://sepolia.basescan.org/tx/0x7791b6e9bea0655a928e720cc6355642b5e2f1b4b50edec82cc92d45bff852d0) | — | — | [`0xf56c47…`](https://lasna.reactscan.net/tx/0xf56c47715f7fd1ee2d501abce77f961d11866b125cae87426c26d0e4289f6d22) |
| 479 | expired | [`0xf56c47…`](https://lasna.reactscan.net/tx/0xf56c47715f7fd1ee2d501abce77f961d11866b125cae87426c26d0e4289f6d22) | [`0xe78be0…`](https://sepolia.basescan.org/tx/0xe78be09c5c0f7cc3db2d512f89e3d2c3d7cbccbf1272fb8b0d2bfaf69b85f045) | — | — | [`0xcfeae9…`](https://lasna.reactscan.net/tx/0xcfeae9e1a6b450ee8955878830168e7948954eb8e6f048f4a910e4b3d1663ec3) |
| 480 | expired | [`0xcfeae9…`](https://lasna.reactscan.net/tx/0xcfeae9e1a6b450ee8955878830168e7948954eb8e6f048f4a910e4b3d1663ec3) | [`0xdfb4f8…`](https://sepolia.basescan.org/tx/0xdfb4f853d3217cb0ee669e0a6152eff3f62e83bde0112ff921bdd6828446c719) | — | — | [`0x3fcc29…`](https://lasna.reactscan.net/tx/0x3fcc29b7e25835abbc7e81e8c7afefecff7d69de5efa978fa18717c04495f054) |
| 481 | expired | [`0x3fcc29…`](https://lasna.reactscan.net/tx/0x3fcc29b7e25835abbc7e81e8c7afefecff7d69de5efa978fa18717c04495f054) | [`0x70d17f…`](https://sepolia.basescan.org/tx/0x70d17f253eef56295cf7c3b01079df6998d8e85ee28ee1866b1ba35483ec735a) | — | — | [`0x0f0543…`](https://lasna.reactscan.net/tx/0x0f054316a13a2a4046ebca0a5ac522e5fd606d77e5851c4f2de3c26cbaf4600a) |
| 482 | expired | [`0x0f0543…`](https://lasna.reactscan.net/tx/0x0f054316a13a2a4046ebca0a5ac522e5fd606d77e5851c4f2de3c26cbaf4600a) | [`0xcd7974…`](https://sepolia.basescan.org/tx/0xcd7974285370098ff84696506167cfc6c8e2d77507c158387c0017dda05e3d74) | — | — | [`0xbd4f4d…`](https://lasna.reactscan.net/tx/0xbd4f4d6dcdaee3bd949cf74481bc5a9b9215acefc21e69fae87b96388bf7c7ac) |
| 483 | expired | [`0xbd4f4d…`](https://lasna.reactscan.net/tx/0xbd4f4d6dcdaee3bd949cf74481bc5a9b9215acefc21e69fae87b96388bf7c7ac) | [`0xca24a9…`](https://sepolia.basescan.org/tx/0xca24a97fed80a1407367aa40f2004e9b8c29716983a596817f4d0fb29005c246) | — | — | [`0x0a646a…`](https://lasna.reactscan.net/tx/0x0a646a9368d1dbb900adda7c0a2e10dc2de8404cbeb5a7e204936b29371b15b4) |
| 484 | expired | [`0x0a646a…`](https://lasna.reactscan.net/tx/0x0a646a9368d1dbb900adda7c0a2e10dc2de8404cbeb5a7e204936b29371b15b4) | [`0x90d5f5…`](https://sepolia.basescan.org/tx/0x90d5f504e155566b14f05c7cf4542ac1123b2dd6661265bed53f9fdbd0c2afb1) | — | — | [`0x98d13f…`](https://lasna.reactscan.net/tx/0x98d13fac612c1d67d5bad68fc5973c6ee4d71031f89106d9059473601fc60c6c) |
| 485 | expired | [`0x98d13f…`](https://lasna.reactscan.net/tx/0x98d13fac612c1d67d5bad68fc5973c6ee4d71031f89106d9059473601fc60c6c) | [`0x4effdc…`](https://sepolia.basescan.org/tx/0x4effdcf74bd3d8686673e92eb518822746ecb964a9a104241f4583bd191b798c) | — | — | [`0x0b4f0f…`](https://lasna.reactscan.net/tx/0x0b4f0f2f760e26f26ae1c385205589578cf9fc4c32272e5d3df0b2395e943979) |
| 486 | expired | [`0x0b4f0f…`](https://lasna.reactscan.net/tx/0x0b4f0f2f760e26f26ae1c385205589578cf9fc4c32272e5d3df0b2395e943979) | [`0x175578…`](https://sepolia.basescan.org/tx/0x175578ca56d1a3ee90ea7c1c5ed84e82ebc4e03e3ef524dfe9e560759bf9b487) | — | — | [`0x2d9b2e…`](https://lasna.reactscan.net/tx/0x2d9b2e231515aec1628fd0cae7fbd37b13b9c0330fc441346e329a1135edb5fd) |
| 487 | expired | [`0x2d9b2e…`](https://lasna.reactscan.net/tx/0x2d9b2e231515aec1628fd0cae7fbd37b13b9c0330fc441346e329a1135edb5fd) | [`0x48281f…`](https://sepolia.basescan.org/tx/0x48281f2084587087abf72824e084569164400a1e64caacfce6fc036224f423f4) | — | — | [`0xa7a782…`](https://lasna.reactscan.net/tx/0xa7a782b417125a8f186fa8e424f5de9f964612544ce62b0af536277de242ff86) |
| 488 | expired | [`0xa7a782…`](https://lasna.reactscan.net/tx/0xa7a782b417125a8f186fa8e424f5de9f964612544ce62b0af536277de242ff86) | [`0xaae0bb…`](https://sepolia.basescan.org/tx/0xaae0bb5110f712f57d1574baa77d65ca2eef21f2b95c2959ed66d459c2a981f3) | — | — | [`0x654020…`](https://lasna.reactscan.net/tx/0x6540200630ba7ad61de337dd33760dae65e644d202d47d7b9e0ca309ff616d69) |
| 489 | expired | [`0x654020…`](https://lasna.reactscan.net/tx/0x6540200630ba7ad61de337dd33760dae65e644d202d47d7b9e0ca309ff616d69) | [`0x5d134f…`](https://sepolia.basescan.org/tx/0x5d134fee1d82c3f1495c2b3d4acc0a848d15310138a1fe68897a314b96f4b203) | — | — | [`0xccd520…`](https://lasna.reactscan.net/tx/0xccd520ac542528ee22575801ffb9281134b17dd25c40c40d3966a340d6faf933) |
| 490 | expired | [`0xccd520…`](https://lasna.reactscan.net/tx/0xccd520ac542528ee22575801ffb9281134b17dd25c40c40d3966a340d6faf933) | [`0xc2b9f1…`](https://sepolia.basescan.org/tx/0xc2b9f1cb54f3ad6415c89f8426ba7df6af9093357c3dd9e616e7578ac0b4301b) | — | — | [`0x9f7a4a…`](https://lasna.reactscan.net/tx/0x9f7a4a59ef883f66042a36c487259cdf65d503eb6696e319be31c096d0049044) |
| 491 | expired | [`0x9f7a4a…`](https://lasna.reactscan.net/tx/0x9f7a4a59ef883f66042a36c487259cdf65d503eb6696e319be31c096d0049044) | [`0xc5a098…`](https://sepolia.basescan.org/tx/0xc5a098c73a67fcd98320383a41d7c88a8a9b477216fca7e7dec3dc1125e0b50b) | — | — | [`0x3f20c8…`](https://lasna.reactscan.net/tx/0x3f20c89e5710276c9e984b4526f1a2aaad3d6af6ca5372a8502031e5f1196229) |
| 492 | expired | [`0x3f20c8…`](https://lasna.reactscan.net/tx/0x3f20c89e5710276c9e984b4526f1a2aaad3d6af6ca5372a8502031e5f1196229) | [`0x30a767…`](https://sepolia.basescan.org/tx/0x30a767d4da5450c671b6c7c6702e16016a5a2f34998cc49a8a90f4015c50f3d5) | — | — | [`0xb75703…`](https://lasna.reactscan.net/tx/0xb75703d544d7806058d8561f1cbf58ccfeb34bc67633c47aaaa5cf7f6621da7d) |
| 493 | expired | [`0xb75703…`](https://lasna.reactscan.net/tx/0xb75703d544d7806058d8561f1cbf58ccfeb34bc67633c47aaaa5cf7f6621da7d) | [`0xbe092e…`](https://sepolia.basescan.org/tx/0xbe092ee77501b180647ab66da0a7d866111224e6128669d7484ce1d64652a998) | — | — | [`0x35800f…`](https://lasna.reactscan.net/tx/0x35800f0b8c88f8ed87244feb30859ce07586627d870e3ff9e0c18b47cc0f4f3f) |
| 494 | expired | [`0x35800f…`](https://lasna.reactscan.net/tx/0x35800f0b8c88f8ed87244feb30859ce07586627d870e3ff9e0c18b47cc0f4f3f) | [`0xda5035…`](https://sepolia.basescan.org/tx/0xda503571257ad137df6c29ff763b484b37ec724f9231e90ba1a2a129e9565184) | — | — | [`0x56174b…`](https://lasna.reactscan.net/tx/0x56174b403e2f232535c7dc3f71ea7163c2d017c797bf19a22a59be3d3e8b2e91) |
| 495 | expired | [`0x56174b…`](https://lasna.reactscan.net/tx/0x56174b403e2f232535c7dc3f71ea7163c2d017c797bf19a22a59be3d3e8b2e91) | [`0xf5a0a3…`](https://sepolia.basescan.org/tx/0xf5a0a3187840b18451747d0244e1f06225def823ce1e2c1bb276be76d7fe7247) | — | — | [`0x764551…`](https://lasna.reactscan.net/tx/0x764551f88e3f371eec9e0fa226b4713f3349226cd7f5bee8f0ec16dacfaede50) |
| 496 | expired | [`0x764551…`](https://lasna.reactscan.net/tx/0x764551f88e3f371eec9e0fa226b4713f3349226cd7f5bee8f0ec16dacfaede50) | [`0x5a8a5c…`](https://sepolia.basescan.org/tx/0x5a8a5cf7c2509957792a3427fd744049f536631e66fcfcd10ad23b31f7e48a7b) | — | — | [`0x27e5c9…`](https://lasna.reactscan.net/tx/0x27e5c9d34b937e298420ca30f300f198034203de3b9f00a9756996f11fd42611) |
| 497 | expired | [`0x27e5c9…`](https://lasna.reactscan.net/tx/0x27e5c9d34b937e298420ca30f300f198034203de3b9f00a9756996f11fd42611) | [`0x484fb0…`](https://sepolia.basescan.org/tx/0x484fb0e80c86184c79a4d60b03a4fe9cf4424998e6f8d8c66efd111aa9ef3f2f) | — | — | [`0x49a6dd…`](https://lasna.reactscan.net/tx/0x49a6ddb09ce4f3a7c9f14ec336f586599483dfd86241e5497a71bdd6b94d1465) |
| 498 | expired | [`0x49a6dd…`](https://lasna.reactscan.net/tx/0x49a6ddb09ce4f3a7c9f14ec336f586599483dfd86241e5497a71bdd6b94d1465) | [`0x3c7bc4…`](https://sepolia.basescan.org/tx/0x3c7bc4e4245050f2a2245aa3e6f4ed843022952b6c02774ef4f9bfb9eaa046a2) | — | — | [`0x4ee208…`](https://lasna.reactscan.net/tx/0x4ee2081667fa2cc00effb0e6c58c6790f5ba3a3f1de58fdc0d115409acf674a5) |
| 499 | expired | [`0x4ee208…`](https://lasna.reactscan.net/tx/0x4ee2081667fa2cc00effb0e6c58c6790f5ba3a3f1de58fdc0d115409acf674a5) | [`0xafe502…`](https://sepolia.basescan.org/tx/0xafe5024233623011fc5e066333f4c6acf0b35d8143358458c5c4712f38af9335) | — | — | [`0x374f74…`](https://lasna.reactscan.net/tx/0x374f7417d6208b6c95d0f9b4861329d161322873cab5d306536d27c93f093265) |
| 500 | expired | [`0x374f74…`](https://lasna.reactscan.net/tx/0x374f7417d6208b6c95d0f9b4861329d161322873cab5d306536d27c93f093265) | [`0xe69b93…`](https://sepolia.basescan.org/tx/0xe69b93708c0160f25c7ae3763a58288500f281c9be6cb7d92c69f3dc2ff51ec0) | — | — | [`0x36060c…`](https://lasna.reactscan.net/tx/0x36060c288e74090a114038bf6231fc58ed9dfe29742b4bbeef711085c857e449) |
| 501 | expired | [`0x36060c…`](https://lasna.reactscan.net/tx/0x36060c288e74090a114038bf6231fc58ed9dfe29742b4bbeef711085c857e449) | [`0x9f9cb5…`](https://sepolia.basescan.org/tx/0x9f9cb5c2b359b06a56f101cb354854ace46982fb05d3f166ced6c6c420529ad8) | — | — | [`0x5ee8a9…`](https://lasna.reactscan.net/tx/0x5ee8a9d020c924a697ca57e8f50e6483da54bd3165d0f03679ad2fbb4587061b) |
| 502 | no_trade | [`0x5ee8a9…`](https://lasna.reactscan.net/tx/0x5ee8a9d020c924a697ca57e8f50e6483da54bd3165d0f03679ad2fbb4587061b) | [`0xb72143…`](https://sepolia.basescan.org/tx/0xb721439fb55e47e99c5fd1d674ecddd72b99351bfa413d5c6ef4e95ebb242f92) | [`0x465e09…`](https://sepolia.basescan.org/tx/0x465e0991042f90e5b8edd807437b7b18653f74f927b71703aeccc4d8f6fde08f) | [`0x8b9f78…`](https://lasna.reactscan.net/tx/0x8b9f78218af62e925d79c4d20b29b036fbcd82979a78d3e5e52880a600c4a795) | [`0x8b9f78…`](https://lasna.reactscan.net/tx/0x8b9f78218af62e925d79c4d20b29b036fbcd82979a78d3e5e52880a600c4a795) |
| 503 | expired | [`0x884abe…`](https://lasna.reactscan.net/tx/0x884abedcec0dabcd01a3646c055bd54777fafb9abefcb23488ae6422a1c9a0ca) | [`0x1bf77d…`](https://sepolia.basescan.org/tx/0x1bf77d1ece0f286ac990ad3f58f1c208ed327b7077c86249d976633cc01c40c0) | — | — | [`0x8844b9…`](https://lasna.reactscan.net/tx/0x8844b9f0e6394fc97554616856aa6b38924a57ebc44faad0ba5ab9ec90ef96d2) |
| 504 | no_trade | [`0x8844b9…`](https://lasna.reactscan.net/tx/0x8844b9f0e6394fc97554616856aa6b38924a57ebc44faad0ba5ab9ec90ef96d2) | [`0x9f07e3…`](https://sepolia.basescan.org/tx/0x9f07e3041bfe6e9e81bfe4051dba2ac417f0be9e1ef61467787a87f84635d7e8) | [`0xe405d3…`](https://sepolia.basescan.org/tx/0xe405d348abbd3b16cc6132840c103be35b1480cf4409ed9ff55d1b8d12736e15) | [`0xf9482d…`](https://lasna.reactscan.net/tx/0xf9482d6ea659aed69609711f0a7aa6cda5104fee84a49c7beb4c589c465f0f76) | [`0xf9482d…`](https://lasna.reactscan.net/tx/0xf9482d6ea659aed69609711f0a7aa6cda5104fee84a49c7beb4c589c465f0f76) |
| 505 | no_trade | [`0x345bd3…`](https://lasna.reactscan.net/tx/0x345bd34f5a8ce7aae4ad20e0601c44dc9c1ae8311d1526a597a3681b2b029f33) | [`0xc03076…`](https://sepolia.basescan.org/tx/0xc03076230f48641df8e55ba2773b462f19c03fb2561399b8a0d35ae5401daf15) | [`0x4f766c…`](https://sepolia.basescan.org/tx/0x4f766c965603f0f08162c6fca5874c0f724652ac6759eebf86056c724d0b9369) | [`0x0a9ffe…`](https://lasna.reactscan.net/tx/0x0a9ffed6cdf732f7973aaf60d43781c0b5f5cd1f7521b48053def9d1dc9075ce) | [`0x0a9ffe…`](https://lasna.reactscan.net/tx/0x0a9ffed6cdf732f7973aaf60d43781c0b5f5cd1f7521b48053def9d1dc9075ce) |
| 506 | expired | [`0x2cf7ac…`](https://lasna.reactscan.net/tx/0x2cf7acd366547d684a762a593e17984a0ab642b5fa7d309d1078c2536ee496fd) | [`0x8b3c50…`](https://sepolia.basescan.org/tx/0x8b3c502199e7db5cf34cbfa0c28072b3272204aa10a30f84689298bebe38575c) | — | — | [`0xd40b09…`](https://lasna.reactscan.net/tx/0xd40b098717631ebd2a5fdc0a290a4ebcd09e32ad127a6cc16651fda90654db8e) |
| 507 | expired | [`0xd40b09…`](https://lasna.reactscan.net/tx/0xd40b098717631ebd2a5fdc0a290a4ebcd09e32ad127a6cc16651fda90654db8e) | [`0xa2939c…`](https://sepolia.basescan.org/tx/0xa2939c9aeea776cabb3c91034109403465bcd789f1a829306edddfccfd486c6d) | — | — | [`0xa7c9da…`](https://lasna.reactscan.net/tx/0xa7c9da270a879eba635515bf0417c6b12d162c24a7a9ec7528322ccefb7da7cb) |
| 508 | expired | [`0xa7c9da…`](https://lasna.reactscan.net/tx/0xa7c9da270a879eba635515bf0417c6b12d162c24a7a9ec7528322ccefb7da7cb) | [`0x683d5f…`](https://sepolia.basescan.org/tx/0x683d5f6a081b22aa4dfeb020ce5d7da42d312870a712c1f5a384c6f824af8c18) | — | — | [`0x2f0a35…`](https://lasna.reactscan.net/tx/0x2f0a354c57d50eaa308c15599b61d6998e282fad9cfb079287bf846f725beeeb) |
| 509 | expired | [`0x2f0a35…`](https://lasna.reactscan.net/tx/0x2f0a354c57d50eaa308c15599b61d6998e282fad9cfb079287bf846f725beeeb) | [`0xf97b1f…`](https://sepolia.basescan.org/tx/0xf97b1fcad5cc53eab54eccea270dcf1c5e496c97fce1acc7de3bf62956f2cce9) | — | — | [`0xad7f50…`](https://lasna.reactscan.net/tx/0xad7f507265f034b4396cecc2c6df82c45c25d37dbd9fb4cd56f605933c4db53b) |
| 510 | expired | [`0xad7f50…`](https://lasna.reactscan.net/tx/0xad7f507265f034b4396cecc2c6df82c45c25d37dbd9fb4cd56f605933c4db53b) | [`0xb258f2…`](https://sepolia.basescan.org/tx/0xb258f2563250ab5ce687134984dc2fb2072af6fb415148113dc6ee5cccce30b3) | — | — | [`0x6115e5…`](https://lasna.reactscan.net/tx/0x6115e5c02474dc45d0191a6a64e6bd1b68ada8883540a70f05953762a1d00d75) |
| 511 | expired | [`0x6115e5…`](https://lasna.reactscan.net/tx/0x6115e5c02474dc45d0191a6a64e6bd1b68ada8883540a70f05953762a1d00d75) | [`0x0fa5af…`](https://sepolia.basescan.org/tx/0x0fa5af2996caff0979292d2d583d063f50408104f7ac27c866cf144d4e16db89) | — | — | [`0xf8a909…`](https://lasna.reactscan.net/tx/0xf8a909c8e7ccc021607d9f0fa278e4c37b851f6fcce032c640a7e5f686e6ca07) |
| 512 | expired | [`0xf8a909…`](https://lasna.reactscan.net/tx/0xf8a909c8e7ccc021607d9f0fa278e4c37b851f6fcce032c640a7e5f686e6ca07) | [`0xf8b8b9…`](https://sepolia.basescan.org/tx/0xf8b8b9bcd74cc8ed88e073e1e89b612f8b543cc46f635e7f1b5fac533c53f380) | — | — | [`0x23a94f…`](https://lasna.reactscan.net/tx/0x23a94f11b27cb1559ebd81934a9393a5916aaee356d3b98b45c00d74a430ef5f) |
| 513 | expired | [`0x23a94f…`](https://lasna.reactscan.net/tx/0x23a94f11b27cb1559ebd81934a9393a5916aaee356d3b98b45c00d74a430ef5f) | [`0xc36a77…`](https://sepolia.basescan.org/tx/0xc36a777b0ccec3193c6654999a9bcf2354f6fd559f9bcbe089c154471f88384e) | — | — | [`0x0c23b7…`](https://lasna.reactscan.net/tx/0x0c23b7c6f5d3c291719fe5ed5c0cdea0beb9cbeb2b50e1c721025149a8640ceb) |
| 514 | expired | [`0x0c23b7…`](https://lasna.reactscan.net/tx/0x0c23b7c6f5d3c291719fe5ed5c0cdea0beb9cbeb2b50e1c721025149a8640ceb) | [`0xc3202f…`](https://sepolia.basescan.org/tx/0xc3202fcb7d8510a015bbe4035d993031ee633cab16327a2b7185e1d14e779cb9) | — | — | [`0xff86e3…`](https://lasna.reactscan.net/tx/0xff86e36364af8d4c318b6fee06d118c750cd29af8a07fd461e22b746dd051599) |
| 515 | expired | [`0xff86e3…`](https://lasna.reactscan.net/tx/0xff86e36364af8d4c318b6fee06d118c750cd29af8a07fd461e22b746dd051599) | [`0x92c485…`](https://sepolia.basescan.org/tx/0x92c4854a35be434f93abe99442226c4ac3d3ed1bfeaaf13a05b52530a4deb462) | — | — | [`0x8a84e6…`](https://lasna.reactscan.net/tx/0x8a84e6acf57413edf490fa77fe3b400edb733905ecb2252d2e355c63c0629287) |
| 516 | expired | [`0x8a84e6…`](https://lasna.reactscan.net/tx/0x8a84e6acf57413edf490fa77fe3b400edb733905ecb2252d2e355c63c0629287) | [`0xa07825…`](https://sepolia.basescan.org/tx/0xa078253f84a3c8f4b536a078884cba985da53d302941973f1ef2a410e8d8b399) | — | — | [`0xaef7d3…`](https://lasna.reactscan.net/tx/0xaef7d36737b46b3af3ced558836783ed4bbd636a65f892786e0bdeb40c78c6ed) |
| 517 | no_trade | [`0xaef7d3…`](https://lasna.reactscan.net/tx/0xaef7d36737b46b3af3ced558836783ed4bbd636a65f892786e0bdeb40c78c6ed) | [`0x9078f9…`](https://sepolia.basescan.org/tx/0x9078f94958d200495afd8eca01d19753cae56799ce0bc0eb54bd08cfd05e9006) | [`0xea995f…`](https://sepolia.basescan.org/tx/0xea995f155a10ddf10f2500cce82143ef29930bc7fa2eeee7c18e3a3e4c0f7df5) | [`0xdeffd2…`](https://lasna.reactscan.net/tx/0xdeffd260909a781f1f7bc6cdb4d0ff39cab66e6ffa9b0a24c7bdda3911b23a94) | [`0xdeffd2…`](https://lasna.reactscan.net/tx/0xdeffd260909a781f1f7bc6cdb4d0ff39cab66e6ffa9b0a24c7bdda3911b23a94) |
| 518 | expired | [`0xdf4801…`](https://lasna.reactscan.net/tx/0xdf4801a5eef701bb37e0ff2757cba1c910763906f8830f8781c68c4edf9460aa) | [`0x41c5ff…`](https://sepolia.basescan.org/tx/0x41c5ff474e39dd2fe4a34e87d5b907140b888f2a3e687981e270fc55d37e4c8f) | — | — | [`0xab0ddb…`](https://lasna.reactscan.net/tx/0xab0ddbc3f0dea95fbdb59ccd74e89695e71dbb01554d3802348306a0b3e085c6) |
| 519 | expired | [`0xab0ddb…`](https://lasna.reactscan.net/tx/0xab0ddbc3f0dea95fbdb59ccd74e89695e71dbb01554d3802348306a0b3e085c6) | [`0x4e44d0…`](https://sepolia.basescan.org/tx/0x4e44d0d06e4e8e74f5c5fd613376eba73b9e79aff3e931ba0cc0f6bf2ee32dc9) | — | — | [`0x207221…`](https://lasna.reactscan.net/tx/0x2072216a783fac3bf6d6fa16630d04400c8c76b0a019548f273747f0ed025903) |
| 520 | expired | [`0x207221…`](https://lasna.reactscan.net/tx/0x2072216a783fac3bf6d6fa16630d04400c8c76b0a019548f273747f0ed025903) | [`0x28205c…`](https://sepolia.basescan.org/tx/0x28205ce2c781df8339cffa589b66c01673550512d60635db0eea53bfdce06c56) | — | — | [`0x6dd8ec…`](https://lasna.reactscan.net/tx/0x6dd8eca834a0851217154546c2394eec00776af45066e9eca8fb09b6245476f2) |
| 521 | expired | [`0x6dd8ec…`](https://lasna.reactscan.net/tx/0x6dd8eca834a0851217154546c2394eec00776af45066e9eca8fb09b6245476f2) | [`0xdff1ac…`](https://sepolia.basescan.org/tx/0xdff1ace201cd887deb61b23f97540dc0493e4fbe1827e7c2d690b24d7351ab75) | — | — | [`0xbb3ef3…`](https://lasna.reactscan.net/tx/0xbb3ef3919f24a9aa5cfd85451516c8363ce1808e25cbd8e00e474177936efdcd) |
| 522 | no_trade | [`0xbb3ef3…`](https://lasna.reactscan.net/tx/0xbb3ef3919f24a9aa5cfd85451516c8363ce1808e25cbd8e00e474177936efdcd) | [`0x9a0874…`](https://sepolia.basescan.org/tx/0x9a0874e3a9df8423c8d3927a28a98aa8812554ab4a05d5ab1b1c6246cb46c28d) | [`0xccd863…`](https://sepolia.basescan.org/tx/0xccd8637b810cd0e66bb18d0c6ebe00afe19bbfa6ea07e68a04e01ddb5e184b12) | [`0xb7f46b…`](https://lasna.reactscan.net/tx/0xb7f46b006f31435d534c4c650d5c30fffcc78c16e398d6d646871609a4cc4a52) | [`0xb7f46b…`](https://lasna.reactscan.net/tx/0xb7f46b006f31435d534c4c650d5c30fffcc78c16e398d6d646871609a4cc4a52) |
| 523 | expired | [`0xb067cb…`](https://lasna.reactscan.net/tx/0xb067cb8739b706daf2bc831a17643378d94a8a5dc4499c9c5bf001f871bf5158) | [`0xc5cfdb…`](https://sepolia.basescan.org/tx/0xc5cfdbea4b4df40b0d42becdb7b0d1474b562f624536e95faed4345197a4daa2) | — | — | [`0x45cbd1…`](https://lasna.reactscan.net/tx/0x45cbd11bbc30f64fcca7a854cf30ea2da6c37a509aade1ab3c556747de8134d9) |
| 524 | expired | [`0x45cbd1…`](https://lasna.reactscan.net/tx/0x45cbd11bbc30f64fcca7a854cf30ea2da6c37a509aade1ab3c556747de8134d9) | [`0x2c60bb…`](https://sepolia.basescan.org/tx/0x2c60bbe1af480863858e6e351ee786e9ec0d2711cb94e70cb46e3187888e378c) | — | — | [`0xffc54c…`](https://lasna.reactscan.net/tx/0xffc54cf783154d56e4c42bd8e53b64c615230797216b1dea8ca9ed1cb1333e70) |
| 525 | expired | [`0xffc54c…`](https://lasna.reactscan.net/tx/0xffc54cf783154d56e4c42bd8e53b64c615230797216b1dea8ca9ed1cb1333e70) | [`0xadfd28…`](https://sepolia.basescan.org/tx/0xadfd28401893801330b7329da246b1cc2610f163ff0d55b65c263ff49ec42635) | — | — | [`0x254d3c…`](https://lasna.reactscan.net/tx/0x254d3c996552b948a9f5ac2ab11c68f34e4ccf0364bc9a0b11cfa5a4e53130e4) |
| 526 | expired | [`0x254d3c…`](https://lasna.reactscan.net/tx/0x254d3c996552b948a9f5ac2ab11c68f34e4ccf0364bc9a0b11cfa5a4e53130e4) | [`0xcf1a12…`](https://sepolia.basescan.org/tx/0xcf1a12307578d11c2e1d176a298a0e6b86fb2888f24a5d6df93212f485dbe96d) | — | — | [`0xa525cb…`](https://lasna.reactscan.net/tx/0xa525cbb1decb67ee418cb0ee7dec10194af43b70075ec4066745490cf2582ea1) |
| 527 | expired | [`0xa525cb…`](https://lasna.reactscan.net/tx/0xa525cbb1decb67ee418cb0ee7dec10194af43b70075ec4066745490cf2582ea1) | [`0x10700f…`](https://sepolia.basescan.org/tx/0x10700f8ed44c7ca7ccb05f0107b8723ebe7939793aa86e624972f92f5d526495) | — | — | [`0xf8ab10…`](https://lasna.reactscan.net/tx/0xf8ab103ba1dcf3a0bdb75c91b697618f8aa43b35c20b20486b68021d84c84218) |
| 528 | no_trade | [`0xf8ab10…`](https://lasna.reactscan.net/tx/0xf8ab103ba1dcf3a0bdb75c91b697618f8aa43b35c20b20486b68021d84c84218) | [`0x0f8a55…`](https://sepolia.basescan.org/tx/0x0f8a556fc4c0f03df9a632145e92ea7c5a81fc913f5a9112a02109c37914f52b) | [`0xbf803c…`](https://sepolia.basescan.org/tx/0xbf803c80b26b3a446929fe00322164b933eefef8f095f76b94b4050f2c21bdd4) | [`0x1ad8a5…`](https://lasna.reactscan.net/tx/0x1ad8a58ba66954ec158666a2f4ee4cd8a0a541bc93c255d2a4b6948843b9ce40) | [`0x1ad8a5…`](https://lasna.reactscan.net/tx/0x1ad8a58ba66954ec158666a2f4ee4cd8a0a541bc93c255d2a4b6948843b9ce40) |
| 529 | expired | [`0x724a5f…`](https://lasna.reactscan.net/tx/0x724a5f3506d74b1f7f1a4a80af02839a1a30ee96ad8b8a79f2254787c8f3f10c) | [`0x1fbfd4…`](https://sepolia.basescan.org/tx/0x1fbfd4cb0ec3e76aa4b8bd2e989d7acfd6eabe481f48912faf3615604253169f) | — | — | [`0x57df66…`](https://lasna.reactscan.net/tx/0x57df66f1f6efc74c07895241daa55e898201578e6d14bb87f78ee713b2965135) |
| 530 | expired | [`0x57df66…`](https://lasna.reactscan.net/tx/0x57df66f1f6efc74c07895241daa55e898201578e6d14bb87f78ee713b2965135) | [`0xb64e94…`](https://sepolia.basescan.org/tx/0xb64e94646e83f0120ffacdbcfb1eccd6e8574d642283d646aeade644ba5f0b89) | — | — | [`0x5f9b9f…`](https://lasna.reactscan.net/tx/0x5f9b9f4113e4b186b79d5f7fb5f43a3ebbf2ab044d368936375aa694d8785143) |
| 531 | no_trade | [`0x5f9b9f…`](https://lasna.reactscan.net/tx/0x5f9b9f4113e4b186b79d5f7fb5f43a3ebbf2ab044d368936375aa694d8785143) | [`0x87b689…`](https://sepolia.basescan.org/tx/0x87b689eb3893ce93d0f70caca128f58c3f5795a63f91bf2f5cce32cb1494babd) | [`0xa652f7…`](https://sepolia.basescan.org/tx/0xa652f74ea835be344254efb9cd0fa69c1a0294772c9ebfac4d4cec3286188231) | [`0x3d50a8…`](https://lasna.reactscan.net/tx/0x3d50a8c3364e13b1041fe8aea7dff33331cf9a433c5730ffb61037dc03763a08) | [`0x3d50a8…`](https://lasna.reactscan.net/tx/0x3d50a8c3364e13b1041fe8aea7dff33331cf9a433c5730ffb61037dc03763a08) |
| 532 | no_trade | [`0x6f66d9…`](https://lasna.reactscan.net/tx/0x6f66d951569ee879b1938ee1814cfa0899879076840847738db24c3c78f1bf4a) | [`0xa23cab…`](https://sepolia.basescan.org/tx/0xa23cab492ee09f5ed1dc500cda68f2be52aa5b09aaa42b0ad5fd0cc74b3115e5) | [`0xba7f9f…`](https://sepolia.basescan.org/tx/0xba7f9f96bb4a80c85ab553e00fd092a129a4217b82e4aa3db5a4839e295656ff) | [`0x38ed21…`](https://lasna.reactscan.net/tx/0x38ed218fbb6c1316a1d6ae2d319360683d0916901b3e0814880898206e946ed2) | [`0x38ed21…`](https://lasna.reactscan.net/tx/0x38ed218fbb6c1316a1d6ae2d319360683d0916901b3e0814880898206e946ed2) |
| 533 | no_trade | [`0x514be5…`](https://lasna.reactscan.net/tx/0x514be5c2f5178a03da72317c219be824f9968e1a4ecf580863eaca1edfcea711) | [`0xd63eb0…`](https://sepolia.basescan.org/tx/0xd63eb004bdb1136405e5992bce95544dba7329215be9e8fb87a6d1acdaf40522) | [`0xcfb911…`](https://sepolia.basescan.org/tx/0xcfb911ee956f29f9c1b378249abc62acbf67510bad0523766132744fd9523822) | [`0xd5f55e…`](https://lasna.reactscan.net/tx/0xd5f55e985e8d36a258ef1a1d57aca6617e095f03b040786c02de8f8aa9d59300) | [`0xd5f55e…`](https://lasna.reactscan.net/tx/0xd5f55e985e8d36a258ef1a1d57aca6617e095f03b040786c02de8f8aa9d59300) |
| 534 | no_trade | [`0x82b20b…`](https://lasna.reactscan.net/tx/0x82b20bb73705242bb50c6847cc1c4b0af6eb9458090d3808b321e9f7637a2d2b) | [`0x84b40a…`](https://sepolia.basescan.org/tx/0x84b40a384089712305d0d14904351a57032be06d75f5fcbc2bcf3f35de030277) | [`0xcb5122…`](https://sepolia.basescan.org/tx/0xcb5122fe57e252cae50aa38411f19deec93be5e0411ea7ab995fda67e2eaae7b) | [`0xf02a25…`](https://lasna.reactscan.net/tx/0xf02a25ccf3fe8d19fc2a0b9172e73ed7b19616b9ef083b2dc4421a15e7a74bb2) | [`0xf02a25…`](https://lasna.reactscan.net/tx/0xf02a25ccf3fe8d19fc2a0b9172e73ed7b19616b9ef083b2dc4421a15e7a74bb2) |
| 535 | no_trade | [`0x011aa8…`](https://lasna.reactscan.net/tx/0x011aa84ed352e52ad8a5620168b8ea53d8a5f27458755a21f16793cedaa4fb05) | [`0x94df67…`](https://sepolia.basescan.org/tx/0x94df67671329d575addbe26cab51240e110c5b53cd4b3c1f0b5ef6429c905ba1) | [`0x9bba13…`](https://sepolia.basescan.org/tx/0x9bba13ea58f7f10452d4e1d8b31acc8cc36c7eff6597301a0f8ae31b323ea814) | [`0xaa4449…`](https://lasna.reactscan.net/tx/0xaa4449c4716d7db4661a9e16b05b4387e4b3665a24bdc16e263fac8e7c4b7fbe) | [`0xaa4449…`](https://lasna.reactscan.net/tx/0xaa4449c4716d7db4661a9e16b05b4387e4b3665a24bdc16e263fac8e7c4b7fbe) |
| 536 | no_trade | [`0x3e9bad…`](https://lasna.reactscan.net/tx/0x3e9bad45ede459c2d263421fcb8659e4f3f7f856ee3f5e5e0056c77438976622) | [`0xd47703…`](https://sepolia.basescan.org/tx/0xd477035d4975199855b144feb4998d3b5d62b56b378957492b32566ec801e56a) | [`0xc3ca24…`](https://sepolia.basescan.org/tx/0xc3ca24696287fae593c66ee1fe847aa2b26249d7e725705915935d87a2ed2e3b) | [`0x5b8227…`](https://lasna.reactscan.net/tx/0x5b8227440ebda9aaa485f6a64b7b29dd1e9c0106a95b53f62fb6dd5a4e84c40b) | [`0x5b8227…`](https://lasna.reactscan.net/tx/0x5b8227440ebda9aaa485f6a64b7b29dd1e9c0106a95b53f62fb6dd5a4e84c40b) |
| 537 | no_trade | [`0x4deed3…`](https://lasna.reactscan.net/tx/0x4deed360133de379c4a65a05844d1970ec44489503f58aa3912b09d295a06518) | [`0x69c556…`](https://sepolia.basescan.org/tx/0x69c556e57d578e63d07715cebbf96c5858e793b16268e9ca74444dcbb330b712) | [`0x0b9225…`](https://sepolia.basescan.org/tx/0x0b92256574defbc2abc4dc199f432f36e5fa24d2b1fdc48adcc0f45a9006b385) | [`0x8ee9a1…`](https://lasna.reactscan.net/tx/0x8ee9a1002ed5bd66e181f567f0564d865ab1a4e8a18769133c8b128ec34b1edb) | [`0x8ee9a1…`](https://lasna.reactscan.net/tx/0x8ee9a1002ed5bd66e181f567f0564d865ab1a4e8a18769133c8b128ec34b1edb) |
| 538 | no_trade | [`0xe31e26…`](https://lasna.reactscan.net/tx/0xe31e26ae3532328a4f6ab1464d303201978fae7cb83e04506ba63384f40a1086) | [`0x375215…`](https://sepolia.basescan.org/tx/0x375215c9fa86a7c5d03597577e1cb17b9ad934fc71e0d4562bf47e2752571d26) | [`0x2515df…`](https://sepolia.basescan.org/tx/0x2515df3a2ac3fa93eb93f3417abc2990297f43ffa242701c3cda160ae5c47f90) | [`0x6a5ef9…`](https://lasna.reactscan.net/tx/0x6a5ef987c79500d87576dd5919e271334fe045c22d2ca6ffd3715d38cca8adce) | [`0x6a5ef9…`](https://lasna.reactscan.net/tx/0x6a5ef987c79500d87576dd5919e271334fe045c22d2ca6ffd3715d38cca8adce) |
| 539 | no_trade | [`0x2bd156…`](https://lasna.reactscan.net/tx/0x2bd156fb2a8688354aef56e8f1078eff155a60f70d49bd7d426b71d7ce84df3a) | [`0xd7f188…`](https://sepolia.basescan.org/tx/0xd7f188bc93f2b26d1104a9565ed30893a2b9ee83c470acd2147baab1a8a4b02f) | [`0xb91015…`](https://sepolia.basescan.org/tx/0xb9101555c31c87d1a21d309cb3e51879c4af4c852063578626ccccb51ef6442e) | [`0x3e069a…`](https://lasna.reactscan.net/tx/0x3e069a1e6de68376cb8e5ca23a69aae65dd3e0f74852809f80fd6cc553e3fd9a) | [`0x3e069a…`](https://lasna.reactscan.net/tx/0x3e069a1e6de68376cb8e5ca23a69aae65dd3e0f74852809f80fd6cc553e3fd9a) |
| 540 | no_trade | [`0xdfd8d6…`](https://lasna.reactscan.net/tx/0xdfd8d6fc1298f6b0652d58e57b9c8ca235bacdc819c7689556b56999cb37f78f) | [`0x4affe4…`](https://sepolia.basescan.org/tx/0x4affe4c84e16d6a9de2c6e3a24f0dc3b48ecc60678dbb79262ea26acc1b62eb3) | [`0xf57232…`](https://sepolia.basescan.org/tx/0xf57232c1412f4fe5b5c06ba2e1f17adf0b54fdfb7c04b470967a2f1f43df017b) | [`0xb457b0…`](https://lasna.reactscan.net/tx/0xb457b0cf1f6dd122c2a67bd24dd353245faee861c4c86b8841684f0595db62c7) | [`0xb457b0…`](https://lasna.reactscan.net/tx/0xb457b0cf1f6dd122c2a67bd24dd353245faee861c4c86b8841684f0595db62c7) |
| 541 | no_trade | [`0xf92061…`](https://lasna.reactscan.net/tx/0xf92061466b1feeb0c7b0ec87e5c600b57ee2af31d0c12e514c6a9dd4207bf8d6) | [`0x1971ff…`](https://sepolia.basescan.org/tx/0x1971ff55d861383f3d261cbe95d4383648ffad6284c2f6d81239f4ef06ca75cd) | [`0x4359bb…`](https://sepolia.basescan.org/tx/0x4359bbb2d899dfa8a3a56f8e7cf2de67456449f0ad3d44da0055e5a75d8dafb3) | [`0x6c3955…`](https://lasna.reactscan.net/tx/0x6c3955d0688257e0c803ab9deca35d24aca1ae440a00c780651ac47dceb34fbc) | [`0x6c3955…`](https://lasna.reactscan.net/tx/0x6c3955d0688257e0c803ab9deca35d24aca1ae440a00c780651ac47dceb34fbc) |
| 542 | no_trade | [`0x7288b3…`](https://lasna.reactscan.net/tx/0x7288b3cd46dfc1b17fcebde0954a716a5252f92a7d349fd37982a59c2911cd4d) | [`0x66eaa7…`](https://sepolia.basescan.org/tx/0x66eaa7cbd2d207d1edaff46dd372bfcadedd3de4075210f1ce6d0f17dc601caa) | [`0x053df4…`](https://sepolia.basescan.org/tx/0x053df4d3791b9ee2defc2976468838164616f23ca90eb93761c3ad37e7863c4d) | [`0x69befc…`](https://lasna.reactscan.net/tx/0x69befc915d052d7aca3e75869de79538c89fc943e7509652aa66ce29cfe4df8b) | [`0x69befc…`](https://lasna.reactscan.net/tx/0x69befc915d052d7aca3e75869de79538c89fc943e7509652aa66ce29cfe4df8b) |
| 543 | no_trade | [`0x57e4c5…`](https://lasna.reactscan.net/tx/0x57e4c5baf3d49c9b6587e27040b9d91cd8d1bf34b04d5c751728fc729e4d78d7) | [`0x1ef87c…`](https://sepolia.basescan.org/tx/0x1ef87cf9ac4bde02ea641462d801478356b7c32bc7ce5e1e7fe54704fdda7903) | [`0x272bb0…`](https://sepolia.basescan.org/tx/0x272bb0d3aac7612b3dbdeb5610d1c5959927eef1b099bc759d1b6bd70be3e4ab) | [`0x3420cd…`](https://lasna.reactscan.net/tx/0x3420cdb61e218964f7210548fe2320a76bd347202a16d2d333533f3759587044) | [`0x3420cd…`](https://lasna.reactscan.net/tx/0x3420cdb61e218964f7210548fe2320a76bd347202a16d2d333533f3759587044) |
| 544 | no_trade | [`0x10ef29…`](https://lasna.reactscan.net/tx/0x10ef29cda957d51d9522541639296520a5245e5622a43ae471b982a2a8e9ae44) | [`0xca8f68…`](https://sepolia.basescan.org/tx/0xca8f680415069aa9a3901a552046b6c52a698270af1ff11e6b3175719671b59d) | [`0x006def…`](https://sepolia.basescan.org/tx/0x006defd7ea175d6527b42458930dc9921cb1ad88b7f73e778fe1f48505aec9d9) | [`0xb831a4…`](https://lasna.reactscan.net/tx/0xb831a4d33ad7c50d1e86430fd947c5421ca1dcf8f64644b67acfabd48543347c) | [`0xb831a4…`](https://lasna.reactscan.net/tx/0xb831a4d33ad7c50d1e86430fd947c5421ca1dcf8f64644b67acfabd48543347c) |
| 545 | no_trade | [`0xbfbccf…`](https://lasna.reactscan.net/tx/0xbfbccf84ca8e1d6be1c3a2365437cc18eb8c68073903452782d8d562c6811771) | [`0xac6526…`](https://sepolia.basescan.org/tx/0xac65261419b286cdca9fdd205d05bbe66d1b47d27a702a93fdc9b07e17e794d3) | [`0xa19f21…`](https://sepolia.basescan.org/tx/0xa19f210e21dcc66b740479c7341ae70dcafb779e67062bc26a8f248059f78c13) | [`0xef9ef4…`](https://lasna.reactscan.net/tx/0xef9ef4cb4bd56a3c6be2e3dd7820eec409c0384dbe722cf01df638bbe3288513) | [`0xef9ef4…`](https://lasna.reactscan.net/tx/0xef9ef4cb4bd56a3c6be2e3dd7820eec409c0384dbe722cf01df638bbe3288513) |
| 546 | no_trade | [`0x38d7b1…`](https://lasna.reactscan.net/tx/0x38d7b1327c683717086254187683e993b84e8fd53010cc82f02dd7bf25e44890) | [`0xdb5c1b…`](https://sepolia.basescan.org/tx/0xdb5c1bdb207bdd4be9895f3369f8ef76f4d0a058931987cef81d213d452831c0) | [`0x5c9c5c…`](https://sepolia.basescan.org/tx/0x5c9c5cae7cda6e152a873616a73783fc0803110003ab86c917c760e98255077d) | [`0xea6c99…`](https://lasna.reactscan.net/tx/0xea6c99e63a76df001e9dea6b9bcf32fde54a3fbfb94c31ed18cc2e3ea7a132e2) | [`0xea6c99…`](https://lasna.reactscan.net/tx/0xea6c99e63a76df001e9dea6b9bcf32fde54a3fbfb94c31ed18cc2e3ea7a132e2) |
| 547 | no_trade | [`0xcb4e8e…`](https://lasna.reactscan.net/tx/0xcb4e8e3b0976f6d19cca0a61fcb731e2a0477d4013d348b90be08197b6dbab4e) | [`0x16c6c4…`](https://sepolia.basescan.org/tx/0x16c6c402358e6acb96b77673fcab45428c1495b7dce523f098b3a95920321eaa) | [`0x13dd87…`](https://sepolia.basescan.org/tx/0x13dd87dfc5f431e7a63ad68e38f285946ca3e988dd5c1ba5c5db43bd15bc39bc) | [`0x0469ea…`](https://lasna.reactscan.net/tx/0x0469eae200787fa23785ed5b3aa3b026b444f1bac71fa80899da56d64e22b187) | [`0x0469ea…`](https://lasna.reactscan.net/tx/0x0469eae200787fa23785ed5b3aa3b026b444f1bac71fa80899da56d64e22b187) |
| 548 | no_trade | [`0x42b588…`](https://lasna.reactscan.net/tx/0x42b58807e3adf55250130c945766a95d2d5f09658d18204ca6242a82f2f4a3c7) | [`0x8788c9…`](https://sepolia.basescan.org/tx/0x8788c9043fff0d4c03d16f1b882e2c598d6a285f3d2a298080cfd89df27cc6e2) | [`0xb5362f…`](https://sepolia.basescan.org/tx/0xb5362ffa0b56e0df077cc85629143039ef93cae1b930506106f3977a44f4b0aa) | [`0xa90230…`](https://lasna.reactscan.net/tx/0xa902304a5a38191a731a86d6079311489575d19188e6977da44e0bb6e6c5f0d9) | [`0xa90230…`](https://lasna.reactscan.net/tx/0xa902304a5a38191a731a86d6079311489575d19188e6977da44e0bb6e6c5f0d9) |
| 549 | no_trade | [`0x28f35d…`](https://lasna.reactscan.net/tx/0x28f35d1d32b8ba13f433c463661f062da532d000e56d5770a6c8067d76a4866e) | [`0x204735…`](https://sepolia.basescan.org/tx/0x2047356ff66c8f22e48dc7226cf9fcef937947d1b2b9fc0c97ee4a60419f49dd) | [`0x02b505…`](https://sepolia.basescan.org/tx/0x02b50548fefae5fb35dffc02a0e46181f79e621da4c7705ee9d4da6810e8ecd2) | [`0xeb01b9…`](https://lasna.reactscan.net/tx/0xeb01b9efc0322a891a2b0c4fc048aed3fbda42ba3c1adccf5222c15dabaa3c8a) | [`0xeb01b9…`](https://lasna.reactscan.net/tx/0xeb01b9efc0322a891a2b0c4fc048aed3fbda42ba3c1adccf5222c15dabaa3c8a) |
| 550 | no_trade | [`0x13c8a8…`](https://lasna.reactscan.net/tx/0x13c8a8dab290cf2ee73fc253f9fc0a57d0d9f2a8e4c1dc04f24d30f54554cbdb) | [`0xc66f5d…`](https://sepolia.basescan.org/tx/0xc66f5d07e0f7d5a1f307821a76acbf024d8c875322a7f70711f97ee0dcb1a7fa) | [`0x470d1b…`](https://sepolia.basescan.org/tx/0x470d1baa64fd62017a57bd3e69d7f8b79d041ee03397991424f9fd6bb21b2e8e) | [`0xc38bda…`](https://lasna.reactscan.net/tx/0xc38bda6d76140625f9698f2b411a06372ef53c94e2628557940e569bf23e97bf) | [`0xc38bda…`](https://lasna.reactscan.net/tx/0xc38bda6d76140625f9698f2b411a06372ef53c94e2628557940e569bf23e97bf) |
| 551 | no_trade | [`0x90628a…`](https://lasna.reactscan.net/tx/0x90628a413846ae3bafb6defbde2763b1b4b6af628357ddb66af946f352af7676) | [`0x8811e0…`](https://sepolia.basescan.org/tx/0x8811e0a50ebaabd689470bbd263132ef3a2c16bdd36737ef81fbb685b86d90e0) | [`0x600a49…`](https://sepolia.basescan.org/tx/0x600a497743979fef9627c7e64494133172b79336315057fd174b25f9e5d28932) | [`0xaabe00…`](https://lasna.reactscan.net/tx/0xaabe00b25796a0ee6198b3387a3b1fc4dd1f64d041fb770e1848ee25d7e91338) | [`0xaabe00…`](https://lasna.reactscan.net/tx/0xaabe00b25796a0ee6198b3387a3b1fc4dd1f64d041fb770e1848ee25d7e91338) |
| 552 | no_trade | [`0xa135b1…`](https://lasna.reactscan.net/tx/0xa135b14f7e1d345a0127f7d4c0c4262b429f8932cd610a2b33ae8999f626a079) | [`0xd6649d…`](https://sepolia.basescan.org/tx/0xd6649d0e56874a3444b0a6d6916a4d36408323f9cc7e0f22c50d1859aa8e1cd9) | [`0x9a91f3…`](https://sepolia.basescan.org/tx/0x9a91f30c6027835e04d78e5f2968d2e1d69c32e110502351c1fab3d67b1dd7d0) | [`0xbc6859…`](https://lasna.reactscan.net/tx/0xbc685982ddfe212f4a6f6d8c74940d282ecfecb54f5b9e455756b8f0b22ce1c0) | [`0xbc6859…`](https://lasna.reactscan.net/tx/0xbc685982ddfe212f4a6f6d8c74940d282ecfecb54f5b9e455756b8f0b22ce1c0) |
| 553 | no_trade | [`0xc7959a…`](https://lasna.reactscan.net/tx/0xc7959aea107746f383cc610f0db3f08d1ef54da3e9207c70dd34bb6d3468b3d6) | [`0xc1a35b…`](https://sepolia.basescan.org/tx/0xc1a35bd7cad1e1a0cc0d7766179ca775638b4b3be3b93e6a3a4b12d080ec8b71) | [`0x426a3a…`](https://sepolia.basescan.org/tx/0x426a3a179b4d6511039a9d74929de8a226e012ba8f281d18ecb516fc6e5e9cce) | [`0x9acd94…`](https://lasna.reactscan.net/tx/0x9acd94ac3c451c1265f2b707188a3bd7a1236af2571fb453208c10a93b2a41b6) | [`0x9acd94…`](https://lasna.reactscan.net/tx/0x9acd94ac3c451c1265f2b707188a3bd7a1236af2571fb453208c10a93b2a41b6) |
| 554 | no_trade | [`0x2ce824…`](https://lasna.reactscan.net/tx/0x2ce824413c779a94354a487bc2d42889106a77ec055cb3a4a6743eb4ab2cf32f) | [`0x23034e…`](https://sepolia.basescan.org/tx/0x23034ea577f979b09a7058db5c503833576bf859dad30ced90ca3ef6f51ca8fe) | [`0x875d6f…`](https://sepolia.basescan.org/tx/0x875d6f31f8ad54273706fc0f90f3ab4009d23147f03b92233d972015c8a1f77a) | [`0x492953…`](https://lasna.reactscan.net/tx/0x4929535956977ab62ca80f34ca1d11b4edeeb9e66f0266b8d591cc726550e087) | [`0x492953…`](https://lasna.reactscan.net/tx/0x4929535956977ab62ca80f34ca1d11b4edeeb9e66f0266b8d591cc726550e087) |
| 555 | no_trade | [`0x4937d8…`](https://lasna.reactscan.net/tx/0x4937d8e03d4b1846910580981fead87338fe4ea4cbbfcd2030c4734bc98bfd38) | [`0xdbf9a1…`](https://sepolia.basescan.org/tx/0xdbf9a159e54adb1a547324b0f47ec15f983e2602a466ade09e95aecbb812be05) | [`0xb81a40…`](https://sepolia.basescan.org/tx/0xb81a40cd5a867f9827410b86e6c1b5f96ddbb25747438f02ab0cb50d33b66ca1) | [`0xe80e5c…`](https://lasna.reactscan.net/tx/0xe80e5ca625da94ea122739c3abef1b77eeb07b7b1f0f9a2038d55d4b5eef83b8) | [`0xe80e5c…`](https://lasna.reactscan.net/tx/0xe80e5ca625da94ea122739c3abef1b77eeb07b7b1f0f9a2038d55d4b5eef83b8) |
| 556 | no_trade | [`0xbe1ddd…`](https://lasna.reactscan.net/tx/0xbe1ddd0592f4fa159cd06a8a39547e96a74b414166f94547e8cd1b9cf2ecf532) | [`0xe918c3…`](https://sepolia.basescan.org/tx/0xe918c34b6d14f8cc7e372b7954e2aaf908a80a4729fd2b86a6108171d1163f30) | [`0x35f8b9…`](https://sepolia.basescan.org/tx/0x35f8b9a20e5d7d9cc2a62d3c6c385d576aa470efb9d02b3c59e8e3ccfc4db3db) | [`0xc7810a…`](https://lasna.reactscan.net/tx/0xc7810a662072d7887d6c57435e6070c90765e248b00f247746747249456895ff) | [`0xc7810a…`](https://lasna.reactscan.net/tx/0xc7810a662072d7887d6c57435e6070c90765e248b00f247746747249456895ff) |
| 557 | no_trade | [`0xe29339…`](https://lasna.reactscan.net/tx/0xe293393475106c3dc22336203d6c6c5c215319e97ce5e00434e7480d4ca27ef0) | [`0xd35017…`](https://sepolia.basescan.org/tx/0xd35017908f5ea78e64938d67d2c16962495077bd16fe54621a98742e97dce90b) | [`0xca1eee…`](https://sepolia.basescan.org/tx/0xca1eeef807342b5177a4fada21d511b193e830c4d5b12b4b38be93c7948df3da) | [`0xdf6241…`](https://lasna.reactscan.net/tx/0xdf6241a00b45e6c2c066e0f96697be8b0139d6ae46f5feaede1cc8fc0ced0cf9) | [`0xdf6241…`](https://lasna.reactscan.net/tx/0xdf6241a00b45e6c2c066e0f96697be8b0139d6ae46f5feaede1cc8fc0ced0cf9) |
| 558 | no_trade | [`0xeb9bf6…`](https://lasna.reactscan.net/tx/0xeb9bf606d62182b26165b052bace8005dff536c6f5d12c9f253e7889218a0bfd) | [`0x3c7635…`](https://sepolia.basescan.org/tx/0x3c7635973d118929eca5d4e2e34f92ecb225882818bd5ede663d5b42198bc2e0) | [`0xc50f6d…`](https://sepolia.basescan.org/tx/0xc50f6dc33b8f8962727e8d83249dab90130ce9693096cd3397059d8a298f600a) | [`0xed8cda…`](https://lasna.reactscan.net/tx/0xed8cda0bbd87905724b738b34d3c24ed050951c37948b5e64d4b418856b4bd19) | [`0xed8cda…`](https://lasna.reactscan.net/tx/0xed8cda0bbd87905724b738b34d3c24ed050951c37948b5e64d4b418856b4bd19) |
| 559 | no_trade | [`0xb6fd7b…`](https://lasna.reactscan.net/tx/0xb6fd7bfe99ece44e201541e49d753f2c8a2bff5de3d2dca298308e809a3d9ae3) | [`0x8c110a…`](https://sepolia.basescan.org/tx/0x8c110a6b0298b22cd0b62b43e20feb742635c4fa52e3c351a30263151038ebf9) | [`0xb164db…`](https://sepolia.basescan.org/tx/0xb164dbdf5d19624b62596a51175eee3896be028566ce0089142a3a356d0e899a) | [`0x0cac6c…`](https://lasna.reactscan.net/tx/0x0cac6cb558a51429093ed6aec72672b25d37f7c37e2cf9810c57898555218dfd) | [`0x0cac6c…`](https://lasna.reactscan.net/tx/0x0cac6cb558a51429093ed6aec72672b25d37f7c37e2cf9810c57898555218dfd) |
| 560 | no_trade | [`0x1290ce…`](https://lasna.reactscan.net/tx/0x1290ce73a6b62607f881885a25741920dc8012fbde3f5e53702ab1ca20997d87) | [`0x1b9cd9…`](https://sepolia.basescan.org/tx/0x1b9cd97d639cb2c6751548c7d24f24a9fb63c76b48651e76b1ff2436bd0638fc) | [`0xea4d12…`](https://sepolia.basescan.org/tx/0xea4d12061d74aa36b1c7f07a041fbcec62a4aeab9e05b09239294d331531aa04) | [`0x7efa0c…`](https://lasna.reactscan.net/tx/0x7efa0c01a67ae8542a73dd3277038feeb63ad2bde5b1ca3b314a7c161c1c0fb8) | [`0x7efa0c…`](https://lasna.reactscan.net/tx/0x7efa0c01a67ae8542a73dd3277038feeb63ad2bde5b1ca3b314a7c161c1c0fb8) |
| 561 | no_trade | [`0x438faa…`](https://lasna.reactscan.net/tx/0x438faa02ca0ac88593d0fcd99a03317103751b443a77daacd8ca9b3449039338) | [`0x73e1fb…`](https://sepolia.basescan.org/tx/0x73e1fb1e00880e93f7f613c85f21553fc8b9132632d900d21b17eab3c38713d2) | [`0x3fc560…`](https://sepolia.basescan.org/tx/0x3fc5604ba2049013cb8682d480978bf2db10dc3064ebaaefc9b896c8f13a31da) | [`0x301881…`](https://lasna.reactscan.net/tx/0x301881724e949d57d571f902646d1db67ee372b88e1e5ca6b7c06e9e1f419f72) | [`0x301881…`](https://lasna.reactscan.net/tx/0x301881724e949d57d571f902646d1db67ee372b88e1e5ca6b7c06e9e1f419f72) |
| 562 | no_trade | [`0x96c5b7…`](https://lasna.reactscan.net/tx/0x96c5b72b5b76c9b5a6fe3bccb532b9245d71e9c684edc0da1f3ccb9e2dd30c4c) | [`0xc0ddac…`](https://sepolia.basescan.org/tx/0xc0ddac9f7dd8c7c22bc6aaba2d9bde2ae393f3f45ae2576e05d345b803fe58ce) | [`0x498dcf…`](https://sepolia.basescan.org/tx/0x498dcf582b7bc432511a9e4836ce60cdbe25829bf37d645304c3751ba7802355) | [`0x940974…`](https://lasna.reactscan.net/tx/0x940974a6f33ac39a7c439389a9e3a49abb113d4396495e192816ea83f4f83ef0) | [`0x940974…`](https://lasna.reactscan.net/tx/0x940974a6f33ac39a7c439389a9e3a49abb113d4396495e192816ea83f4f83ef0) |
| 563 | no_trade | [`0xc67630…`](https://lasna.reactscan.net/tx/0xc676305967a2986bebc60e6adfb85cf40ac11dbe36aff1f6dbf07baf96cf327e) | [`0x26abae…`](https://sepolia.basescan.org/tx/0x26abaee0df1402b11e8fd739a61da6a50d782d7287576851cbab22c5d74660dd) | [`0xeab72b…`](https://sepolia.basescan.org/tx/0xeab72bd4396775e0176b88d71c3652b867869d6960e7e98db87f3d6d084b6b58) | [`0x5949e8…`](https://lasna.reactscan.net/tx/0x5949e868718a7aa96261344c7cfa0ab6cf0205e7440999b291e24eeff53678eb) | [`0x5949e8…`](https://lasna.reactscan.net/tx/0x5949e868718a7aa96261344c7cfa0ab6cf0205e7440999b291e24eeff53678eb) |
| 564 | no_trade | [`0xff26e0…`](https://lasna.reactscan.net/tx/0xff26e03449556a1082cdd60985a70ef0a74cee77a69da928edd5571a4d503986) | [`0x98dd49…`](https://sepolia.basescan.org/tx/0x98dd493e088a04d97ca4928a581ef69ae3f665092692558bfe571d43864e0513) | [`0x8a5e93…`](https://sepolia.basescan.org/tx/0x8a5e9331715eef3442704d776655f43d0a20e2beef68a05f2b027534fae9d0e0) | [`0x5cea74…`](https://lasna.reactscan.net/tx/0x5cea74090e0d522c2b5eff42de917398a0125b1d0f3e57ac7e30bf8113d97308) | [`0x5cea74…`](https://lasna.reactscan.net/tx/0x5cea74090e0d522c2b5eff42de917398a0125b1d0f3e57ac7e30bf8113d97308) |
| 565 | no_trade | [`0xa11317…`](https://lasna.reactscan.net/tx/0xa1131747afa7bb141e71e2b6a6c282e5a0d35a788849c26746fe4737901aa9d6) | [`0x97e621…`](https://sepolia.basescan.org/tx/0x97e6215a3c9de563d84af6cba41536d0a237677a790cfff0b69faabfd5485b04) | [`0xad0fa6…`](https://sepolia.basescan.org/tx/0xad0fa6e9ac9f6c292e8abca91b8496e87e1ff72851de4212d72d116a272a7f89) | [`0xf37626…`](https://lasna.reactscan.net/tx/0xf37626e0a67c79fea6494059b50a230e84a19713881196081d0e2a3fbabfbb71) | [`0xf37626…`](https://lasna.reactscan.net/tx/0xf37626e0a67c79fea6494059b50a230e84a19713881196081d0e2a3fbabfbb71) |
| 566 | no_trade | [`0xd952ea…`](https://lasna.reactscan.net/tx/0xd952ea0abac65caa72d0cae9851b1cd05c1d0cc0f7cde09dc418fd6ea89a02d7) | [`0x692faa…`](https://sepolia.basescan.org/tx/0x692faa0b6fd45a54f53feed9f22506791782490b4aa3aea21a7d927049d06b01) | [`0x4bd5d4…`](https://sepolia.basescan.org/tx/0x4bd5d4c443982cdc994304e0c39fbab7205dbcb1bd212290dd717a89d511b667) | [`0xa37236…`](https://lasna.reactscan.net/tx/0xa37236ba51f4e9148ae91e33628fface1776250df7259b4b20d97b13421a1787) | [`0xa37236…`](https://lasna.reactscan.net/tx/0xa37236ba51f4e9148ae91e33628fface1776250df7259b4b20d97b13421a1787) |
| 567 | no_trade | [`0xa9358c…`](https://lasna.reactscan.net/tx/0xa9358c83e58dd600211ae11ff5252342ca174fe5140d173712b14c120939cc17) | [`0xf9b27a…`](https://sepolia.basescan.org/tx/0xf9b27a71a55f82e5d7cfd2561ffdacbfb9d23e4fea747394f55db8e0e9bd5b75) | [`0x8e4a32…`](https://sepolia.basescan.org/tx/0x8e4a3287b41b421d0a4bb597f8db2dc8e695951151fe2f489716103f842db2d7) | [`0xa5084a…`](https://lasna.reactscan.net/tx/0xa5084a3b2cd983988f3fca83153814d37cc9f3cf50beb86a6db6f6ff52d2da0e) | [`0xa5084a…`](https://lasna.reactscan.net/tx/0xa5084a3b2cd983988f3fca83153814d37cc9f3cf50beb86a6db6f6ff52d2da0e) |

## The five things the judges are asked to look for

1. **A clamped proposal.** Cycle 7: the model asked for 9669 bps, the contract allowed 4000 bps. Clamp bits: LP_ABOVE_MAX. Transaction: [`0x0ed24a…`](https://lasna.reactscan.net/tx/0x0ed24a17a6f20cecf751913755d6aa5b9f0cb0a37c3fb66c3c86f7aaa625cd5f)
2. **The economic veto.** Cycle 1: the fee edge did not clear the contract's margin (an edge it has not yet measured counts as none), so it sent the allocation to zero on its own. The vetoes made on a measured edge are tabulated in the README, section "The measured veto, on chain". Clamp bits: LP_ABOVE_MAX, ECONOMIC_VETO. Transaction: [`0x2e3d77…`](https://lasna.reactscan.net/tx/0x2e3d770c64dbbf17a904dae5518f25a6a16c4c22de9adda12683219c97fd606c)
3. **Funds actually moving.** Cycle 7: the vault took a 3999 bps liquidity position worth $40,000.28 out of a $100,000.71 vault. Transaction: [`0xca0880…`](https://sepolia.basescan.org/tx/0xca0880155d019e507a8839536fa67535c0541db91cfab603b71a787a3b46d0ff)
   The fee edge this cycle acted on was measured from the scripted market-maker swaps listed above, not from organic flow.
4. **The contract acting without the model.** Cycle 8: the contract measured 9012 bps of volatility, over the user's exit level, and pulled the position to zero with no proposal in sight. Transaction: [`0x4111d6…`](https://lasna.reactscan.net/tx/0x4111d6ae5548e17a4198c4df4a4f339f8c46053d1cfd53f799f36a22df3b4385)
   The volatility that triggered this exit came from the scripted 18,000 bps price move: [`0x7500df…`](https://sepolia.basescan.org/tx/0x7500dfa2eec8d304f9f0cfbc0b49c6513c330f74ff7ab9c48454d76592a24598). The contract's decision is real; the market move is not.
5. **A proposal refused before execution.** Cycle 5: refused with CYCLE_MISMATCH. The agent's proposal carries no authority: the contract checked it and threw it away. Transaction: [`0xfd2343…`](https://lasna.reactscan.net/tx/0xfd23438fdd75877a31cfb49007413aea0a6852367b5a21b5827f53640d50b711)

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
| 7 | 21s | 20s | 22s |
| 9 | 28s | 27s | — |
| 10 | 29s | 28s | — |
| 11 | 34s | 34s | — |
| 12 | 41s | 40s | — |
| 13 | 23s | 22s | — |
| 14 | 42s | 41s | — |
| 15 | 50s | 50s | — |
| 16 | 48s | 47s | — |
| 17 | 53s | 52s | — |
| 19 | 638s | — | — |
| 65 | 51s | 50s | — |
| 66 | 37s | 36s | — |
| 135 | 443s | 442s | — |
| 136 | 164s | 164s | — |
| 137 | 105s | 104s | — |
| 143 | 210s | 209s | — |
| 144 | 59s | 58s | — |
| 145 | 40s | 40s | — |
| 146 | 50s | 49s | — |
| 147 | 56s | 55s | — |
| 148 | 173s | 172s | — |
| 149 | 146s | 145s | — |
| 150 | 126s | 125s | — |
| 151 | 34s | 33s | — |
| 152 | 34s | 33s | — |
| 153 | 27s | 26s | — |
| 154 | 24s | 23s | — |
| 155 | 24s | 24s | — |
| 156 | 24s | 24s | — |
| 160 | 18983s | — | — |
| 178 | 1341s | — | — |
| 179 | 315s | 315s | — |
| 180 | 65s | 64s | — |
| 181 | 410s | 409s | — |
| 182 | 40s | 39s | — |
| 183 | 57s | 56s | — |
| 184 | 63s | 63s | — |
| 185 | 293s | 292s | — |
| 191 | 52s | 51s | — |
| 192 | 69s | 68s | — |
| 193 | 46s | 45s | — |
| 194 | 39s | 38s | — |
| 195 | 42s | 41s | — |
| 207 | 448s | 447s | — |
| 248 | 29s | 28s | — |
| 249 | 74s | 73s | — |
| 250 | 188s | 187s | — |
| 251 | 64s | 63s | — |
| 252 | 43s | 43s | — |
| 253 | 59s | 59s | — |
| 254 | 54s | 53s | — |
| 255 | 84s | 83s | — |
| 256 | 55s | 55s | — |
| 257 | 246s | 245s | — |
| 293 | 10316s | — | — |
| 303 | 98s | 97s | — |
| 305 | 239s | 239s | — |
| 306 | 134s | 133s | — |
| 307 | 38s | 37s | — |
| 308 | 43s | 43s | — |
| 317 | 397s | 396s | — |
| 318 | 83s | 82s | — |
| 319 | 27s | 26s | — |
| 320 | 394s | 393s | — |
| 321 | 28s | 27s | — |
| 322 | 55s | 54s | — |
| 323 | 29s | 28s | — |
| 324 | 23s | 23s | — |
| 325 | 27s | 27s | — |
| 326 | 48s | 47s | — |
| 327 | 26s | 25s | — |
| 328 | 21s | 20s | — |
| 330 | 1946s | — | — |
| 332 | 75s | 74s | — |
| 333 | 88s | 86s | — |
| 334 | 44s | 43s | — |
| 335 | 130s | 130s | — |
| 336 | 128s | 127s | — |
| 337 | 144s | 144s | — |
| 338 | 202s | 200s | — |
| 339 | 43s | 43s | — |
| 340 | 262s | 261s | — |
| 341 | 34s | 34s | — |
| 342 | 66s | 65s | — |
| 344 | 73s | 73s | — |
| 345 | 37s | 36s | — |
| 346 | 64s | 63s | — |
| 347 | 42s | 42s | — |
| 348 | 41s | 40s | — |
| 349 | 48s | 47s | — |
| 350 | 41s | 40s | — |
| 351 | 44s | 44s | — |
| 352 | 41s | 41s | — |
| 397 | 478s | 477s | — |
| 398 | 20s | 19s | — |
| 399 | 154s | 154s | — |
| 400 | 46s | 45s | — |
| 401 | 32s | 31s | — |
| 402 | 31s | 30s | — |
| 403 | 31s | 31s | — |
| 404 | 35s | 34s | — |
| 405 | 38s | 38s | — |
| 407 | 54s | 53s | — |
| 408 | 280s | 279s | — |
| 409 | 36s | 35s | — |
| 410 | 33s | 32s | — |
| 411 | 195s | 194s | — |
| 412 | 274s | 274s | 275s |
| 417 | 517s | 516s | — |
| 418 | 54s | 54s | — |
| 419 | 42s | 42s | 44s |
| 420 | 55s | 54s | — |
| 421 | 61s | 60s | — |
| 422 | 50s | 49s | — |
| 423 | 105s | 104s | — |
| 424 | 93s | 92s | — |
| 425 | 38s | 37s | — |
| 426 | 45s | 44s | — |
| 427 | 38s | 37s | — |
| 428 | 42s | 42s | — |
| 429 | 42s | 41s | — |
| 430 | 51s | 50s | — |
| 431 | 87s | 87s | — |
| 432 | 51s | 51s | — |
| 433 | 45s | 44s | — |
| 434 | 48s | 47s | — |
| 435 | 65s | 65s | — |
| 436 | 51s | 50s | — |
| 437 | 56s | 55s | — |
| 438 | 42s | 41s | — |
| 439 | 42s | 41s | — |
| 440 | 463s | 463s | — |
| 441 | 205s | 205s | — |
| 442 | 46s | 46s | — |
| 443 | 43s | 42s | — |
| 444 | 46s | 45s | — |
| 445 | 101s | 101s | — |
| 446 | 36s | 36s | — |
| 447 | 42s | 42s | — |
| 448 | 41s | 41s | — |
| 449 | 53s | 53s | — |
| 502 | 44s | 44s | — |
| 504 | 37s | 37s | — |
| 505 | 72s | 71s | — |
| 517 | 44s | 43s | — |
| 522 | 422s | 421s | — |
| 528 | 64s | 63s | — |
| 531 | 182s | 182s | — |
| 532 | 55s | 54s | — |
| 533 | 62s | 61s | — |
| 534 | 42s | 41s | — |
| 535 | 40s | 39s | — |
| 536 | 249s | 249s | — |
| 537 | 50s | 50s | — |
| 538 | 52s | 52s | — |
| 539 | 159s | 159s | — |
| 540 | 58s | 58s | — |
| 541 | 57s | 57s | — |
| 542 | 86s | 86s | — |
| 543 | 103s | 103s | — |
| 544 | 92s | 92s | — |
| 545 | 72s | 71s | — |
| 546 | 45s | 44s | — |
| 547 | 43s | 42s | — |
| 548 | 41s | 41s | — |
| 549 | 46s | 45s | — |
| 550 | 45s | 44s | — |
| 551 | 47s | 47s | — |
| 552 | 48s | 48s | — |
| 553 | 48s | 48s | — |
| 554 | 50s | 49s | — |
| 555 | 41s | 41s | — |
| 556 | 40s | 39s | — |
| 557 | 36s | 35s | — |
| 558 | 44s | 43s | — |
| 559 | 40s | 39s | — |
| 560 | 38s | 37s | — |
| 561 | 32s | 31s | — |
| 562 | 35s | 35s | — |
| 563 | 35s | 35s | — |
| 564 | 38s | 37s | — |
| 565 | 34s | 33s | — |
| 566 | 34s | 33s | — |
| 567 | 35s | 35s | — |

* Open → proposal: median **48s**, worst **18983s** over 191 cycles.
* Open → enforced: median **47s**, worst **516s** over 186 cycles.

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
| 5 | rejected | Lasna | `0xfd23438fdd75877a31cfb49007413aea0a6852367b5a21b5827f53640d50b711` |
| 5 | noTrade | Lasna | `0x359103353683ad74d3c7047324bd358f54b46ea14a0456311b5b4ede2fa8d491` |
| 6 | opened | Lasna | `0xe946cf6b8e777badb7f1516b06e5d73ff3e4a24a42512438393b6d1b22d0416e` |
| 6 | requested | Base Sepolia | `0xc88e13b2657dcc16d45867a0b856a7faebb35e234bb054b553ae5dfaf3409655` |
| 6 | posted | Base Sepolia | `0xea0988a223cc0c7323b0f77b20081a27aa68d9457c75b5bc2e497333f3ec8f61` |
| 6 | evaluated | Lasna | `0x21162d335770ebf0704a018a36ed398812914e370e2d8a6958f6a5c9d8f41e38` |
| 6 | noTrade | Lasna | `0x21162d335770ebf0704a018a36ed398812914e370e2d8a6958f6a5c9d8f41e38` |
| 7 | opened | Lasna | `0xf8548d12fa49e91c15056bac9ddf7d582eeab736246379e4fca2f02ee7376f68` |
| 7 | requested | Base Sepolia | `0x0fc56e632164a1d7941c179e3d33d4ed16e07037a29cee4b0aebb60b62d4481c` |
| 7 | posted | Base Sepolia | `0xd86e97d01c716e33d2f193779cc7e2324f659f3fae81f40448aba21a0e5a468c` |
| 7 | evaluated | Lasna | `0x0ed24a17a6f20cecf751913755d6aa5b9f0cb0a37c3fb66c3c86f7aaa625cd5f` |
| 7 | rebalanceRequested | Lasna | `0x0ed24a17a6f20cecf751913755d6aa5b9f0cb0a37c3fb66c3c86f7aaa625cd5f` |
| 7 | rebalanced | Base Sepolia | `0xca0880155d019e507a8839536fa67535c0541db91cfab603b71a787a3b46d0ff` |
| 8 | rebalanceRequested | Lasna | `0x4111d6ae5548e17a4198c4df4a4f339f8c46053d1cfd53f799f36a22df3b4385` |
| 8 | rebalanced | Base Sepolia | `0x8256bc064ca65f6adc98dcdae544e18b611772cba42ec72cac8de81f1f9d24e9` |
| 8 | autonomousExit | Lasna | `0x4111d6ae5548e17a4198c4df4a4f339f8c46053d1cfd53f799f36a22df3b4385` |
| 9 | opened | Lasna | `0x8413accf82865e8e3608cb19b500df475bec737a54dd3b4ba5714f5d644f4919` |
| 9 | requested | Base Sepolia | `0xece54a0dceeea28587ef5c8640d2753372f13800c0ae428587ba2bc73ee7f319` |
| 9 | posted | Base Sepolia | `0x1b1431b82e165722b973045359df77e7248c349361b7f0820ae3a9fccd633054` |
| 9 | evaluated | Lasna | `0x8464f98c167aea4d7ef2d18a58512f42b9c3bb5a261da9ed0cc3c94916b7cd59` |
| 9 | noTrade | Lasna | `0x8464f98c167aea4d7ef2d18a58512f42b9c3bb5a261da9ed0cc3c94916b7cd59` |
| 10 | opened | Lasna | `0xc1e5dd4c986a60a58aa8370f9ed7f7797550b21189b06278e959fb59c39df07b` |
| 10 | requested | Base Sepolia | `0x7c1c7562c5c82de975efe25563b2d43cc3b33aca1da905bd3b7b0ba97fb1adc5` |
| 10 | posted | Base Sepolia | `0xd22c3195673fe817b9d8e5a6657a24ecd07713a7fd5c32d501350c3039f29295` |
| 10 | evaluated | Lasna | `0x829a77b7c0c9c49143922d39df1fa39d9437325ff638ba797a4a7549fd9459ae` |
| 10 | noTrade | Lasna | `0x829a77b7c0c9c49143922d39df1fa39d9437325ff638ba797a4a7549fd9459ae` |
| 11 | opened | Lasna | `0x015176301b7234adf417f5d312c53731a3d2532a90b2ff36b5793b9d042deb03` |
| 11 | requested | Base Sepolia | `0x53968ef9afbd9f1a31732cb3f24b3666935e5fe12537aead3d1e7c3248951fed` |
| 11 | posted | Base Sepolia | `0x62175bb5f3d70ca4819dfb6a3f318888b3a6d670b0f21ea29835af24acce53bc` |
| 11 | evaluated | Lasna | `0x538a7ed2836621ba0bd7e51cfb39a41a7b48aa90bc7a9efa3ae60086dea4491f` |
| 11 | noTrade | Lasna | `0x538a7ed2836621ba0bd7e51cfb39a41a7b48aa90bc7a9efa3ae60086dea4491f` |
| 12 | opened | Lasna | `0xb2d090b7bbcbc5987732e416ae9d75379789ae03da0bae52e4dff644fb85217b` |
| 12 | requested | Base Sepolia | `0x81858b1dfe68cc8e1de2ed4168af7c7bbc4671a4a90ab05f449fc3559f82afd8` |
| 12 | posted | Base Sepolia | `0xc4cc53f1b2c05b8bbb9dc7194ab2f2f08e89fb5c53a44b494fc19aaf7b88d4ca` |
| 12 | evaluated | Lasna | `0x56620d8339d66f0506fbe8da94f33ee1481e6455e13d6b24ed40b046220a2458` |
| 12 | noTrade | Lasna | `0x56620d8339d66f0506fbe8da94f33ee1481e6455e13d6b24ed40b046220a2458` |
| 13 | opened | Lasna | `0x8b5a03e090bd7bec7335f0a9f5061c26c37a9f3b6a13262cb96dcfcc6e29646a` |
| 13 | requested | Base Sepolia | `0x590e5795e92405663e6f1bcf74bf20e3399944a6290cb2cf6c5b7e37cf83537f` |
| 13 | posted | Base Sepolia | `0x85413d62685bef94967b61ec3c9a404abf6a66468a7257da9f53012cb7a3046b` |
| 13 | evaluated | Lasna | `0xa100d033428a31e26efcc60d3dcc03e0dc4a0ac5ec522daf91037de742bec64b` |
| 13 | noTrade | Lasna | `0xa100d033428a31e26efcc60d3dcc03e0dc4a0ac5ec522daf91037de742bec64b` |
| 14 | opened | Lasna | `0x8d2efb8dfe4c0471e7ea4f3b46d766b75a8f274fbdbe871efc543cb5e62bd722` |
| 14 | requested | Base Sepolia | `0x2d8bf001360ec115fb6baafdb2a3ccf9c40b823b8817f40b38e08fe91faa2e0e` |
| 14 | posted | Base Sepolia | `0x46019d940abc19427ce719b8f69c6b085b670ceb6248ecac965031b204d63184` |
| 14 | evaluated | Lasna | `0x3539da20b7d9d088d3731df942575a4b4d331d34d1cd4b233664f7f120574c4c` |
| 14 | noTrade | Lasna | `0x3539da20b7d9d088d3731df942575a4b4d331d34d1cd4b233664f7f120574c4c` |
| 15 | opened | Lasna | `0x82df5497ee737443c8cc58ccbfdd253cbff72d98203d11613807133d6fabe7ae` |
| 15 | requested | Base Sepolia | `0x19e5203ffc288505eeb7e0c10248ecc90da167a77c47cdee7520dbff37739968` |
| 15 | posted | Base Sepolia | `0xe67a8dcd053827db6f56f18f7dcd233e5e2af144902313d3199d4b908e9ce162` |
| 15 | evaluated | Lasna | `0xb79e5be5a493b2488c6d344396e64a21ed4cd7a2dd3a655bddfac6e400999b79` |
| 15 | noTrade | Lasna | `0xb79e5be5a493b2488c6d344396e64a21ed4cd7a2dd3a655bddfac6e400999b79` |
| 16 | opened | Lasna | `0x5bb484ebf796c282821665f47fd1149bb8df1692058aec1a4ec00be327256c39` |
| 16 | requested | Base Sepolia | `0x68dc059091b9a24eb6b02ef3fa3cff2864988f86583af631fb478c547341b232` |
| 16 | posted | Base Sepolia | `0x0ad7e657cfd0f907b2b0e82cf7effbc4a15e5c1a67bad4cb3cfddf301b16c87b` |
| 16 | evaluated | Lasna | `0x6523269ed111b8379817de5d44b2a32432f31f160b27753474a120d751d39473` |
| 16 | noTrade | Lasna | `0x6523269ed111b8379817de5d44b2a32432f31f160b27753474a120d751d39473` |
| 17 | opened | Lasna | `0xba43772638237f2c857528a1a8f44b4cffbe9bffb478a537c61a61b076024623` |
| 17 | requested | Base Sepolia | `0x7c3a33b437a7b110054c2faad91e94ea99709bc1362e3fb57997d623c86539b6` |
| 17 | posted | Base Sepolia | `0x81c0a06a1ebcd28114d4f70e3a91c45845f4e095571665fc85246cb437817e7a` |
| 17 | evaluated | Lasna | `0x77150860fa7073f5f4418ec45698f47428a6ea14f2f6ff41d91af0fb658c1c7c` |
| 17 | noTrade | Lasna | `0x77150860fa7073f5f4418ec45698f47428a6ea14f2f6ff41d91af0fb658c1c7c` |
| 18 | opened | Lasna | `0x270a5fa4d4db657f1989b3a25485221e0f4eb381d6622fc98f746cad7737d660` |
| 18 | requested | Base Sepolia | `0x3a23b063841dc5bb31bf971417e08afdd52e8314ba2d8afcb89d9640de2df208` |
| 19 | opened | Lasna | `0x5a069e41e0d3c1f8aa3b89650722f3ae5aa2a12c7e248f54a2ef277b0575ae92` |
| 19 | requested | Base Sepolia | `0xf8758d205688937572ab6bd43c4dd24c3339eedd33edc3ec2217719506a60418` |
| 19 | posted | Base Sepolia | `0xf8e553a1aa61add191c00b27b69360fe9b63d23223d2b320b56cf507ad51d6e7` |
| 19 | rejected | Lasna | `0x742e4e01c922d498e4a8cc9a774583f4a9a5cb5b5b86c4444e273f8db9033fe2` |
| 20 | opened | Lasna | `0xcabf6248d2920ddad8e102d877ad681b1138a38615018d06d023311f11b3ed4f` |
| 20 | requested | Base Sepolia | `0x47759bc3fa3cfd7e9032ab6432e832bcb99a83528499e1b72f56f7710ec92ac4` |
| 21 | opened | Lasna | `0x66d045fd645f0fdd4341e0fbb3bcbb311b583435f1599dc25a2b7ff37b5b9d1b` |
| 21 | requested | Base Sepolia | `0x4b98bbcce61becc3e41c3bdcee0d4a795ab5994d893d00cbbb86fd501bee0e97` |
| 22 | opened | Lasna | `0x1a6a13cf3978664de721c40500f6c799755ed8a136fc2f9fceb9505fb3246964` |
| 22 | requested | Base Sepolia | `0x5580658f612282ad056aa6d27d536e2c3e4df9631198fc9c2ad0de2857aa924c` |
| 23 | opened | Lasna | `0x27fe263f0d3d39981a2b5cac32bf02ed5bb326899bca984d5a4a0ba6135ae535` |
| 23 | requested | Base Sepolia | `0x6def1cb7720b7040781e0a0443cb5e1c6ab9356b12bf4625a1b4784233f5b59d` |
| 24 | opened | Lasna | `0x1af76b5366cb6bf95753cba56872669cc2b741f2453068bfe4635c2d2748740c` |
| 24 | requested | Base Sepolia | `0xc815258fbce0e16c452c639c3165f43d5a1a6d5f579bdecf638beb040b12e0ad` |
| 25 | opened | Lasna | `0x430b146985b80d9979fbf207d878506b0915eb49231ee4f60c3cd2c2b58b03b8` |
| 25 | requested | Base Sepolia | `0xf511c501f35ffc8905e7d8bfbc9eee8910b43ecc6a2897ccdb2714429cca06e2` |
| 26 | opened | Lasna | `0x3f61d88bfe8fc52534cb91271a968510e0a84d57f69bc3ad7dcba40d183669eb` |
| 26 | requested | Base Sepolia | `0xd5f0cba06b17408695bd63c6c2a14737af3b1f41e3ea58070a87c24648353018` |
| 27 | opened | Lasna | `0x310c412bb429399211d33a725f7df63bf66f6ef70e2fbf9923febbf1a6b5d94f` |
| 27 | requested | Base Sepolia | `0xe467c93b6722979becd9d499b1f7d14efc663c412ce3113070079de0a5a47999` |
| 28 | opened | Lasna | `0xcb9b3bc3be0f133fd052b863af348910869c9a0f99f250b7760a48ca2cf35b54` |
| 28 | requested | Base Sepolia | `0xa7c66dd905cbf24ae952a92e34b3b3b3c81dc8f4b404ca8bdebce549bfce4f2f` |
| 29 | opened | Lasna | `0xf8dc5fd98a7f22546a8889da7722683654354419f908097557a3cad1284da5d0` |
| 29 | requested | Base Sepolia | `0x6de3adf81e7b2f6d1014a917653e7fe596f85eb6429a67b5a4cb90a2c49c9a14` |
| 30 | opened | Lasna | `0x52d85b3859c8effd3b7e8ba3f202b316fd39ab6d91b2c402167ecc579ca13551` |
| 30 | requested | Base Sepolia | `0x9cb906d58aa304bf7cf05dae4bdfdeb71b144acb0ade1740424c24b0ac63f4ab` |
| 31 | opened | Lasna | `0x71bf979deb54c13525b3e6ac689276862c4fc6c6a34688578e7d003b3f0e0f90` |
| 31 | requested | Base Sepolia | `0x59516b880d5bedfd80cc67d7cefeddb2c9419e204e24263f3b089e84225f71b4` |
| 32 | opened | Lasna | `0x3d3e4573b32d6ef19503d9e1146be8306710164913cd55100563ac7dc3d4ce2d` |
| 32 | requested | Base Sepolia | `0x5813b0d16257f695df2a265b85e31e0f01484d8bf2349ef3c37e8dc3977c5273` |
| 33 | opened | Lasna | `0x3798f473e7f6ee8a80c5d80e5bd31589523b3f92f138129956de7f9771ae2133` |
| 33 | requested | Base Sepolia | `0xc315a16bd62c8efe63e62f467f6a90ff5695220ef89837a91994d671f96b1e8e` |
| 34 | opened | Lasna | `0xae8179130d94ddaa07d58283dc900acd5858837fdd08d5c1e4a24e80c8bb131f` |
| 34 | requested | Base Sepolia | `0x10535fde33541d462b61dada9aa1c2c4fc9658502d08bb34e1bed786806f38bf` |
| 35 | opened | Lasna | `0x11cddb6d82fb80ed1b4964b2b637f3ff1a6d0bc2f23b648544bd6f9cb56dccab` |
| 35 | requested | Base Sepolia | `0xdb4ee686a1209ee710250b817fb0d41551a76aa86dea706cf70cd2b29b8e95e8` |
| 36 | opened | Lasna | `0xba53fc8ce0f443cf1e0c8b16d0d0a81a9010cfd0410ac1654284013e682a20dd` |
| 36 | requested | Base Sepolia | `0xa0772549098ed0982da620b08c981bd480e19c4b8e106c79d2e07375e9968168` |
| 37 | opened | Lasna | `0xa3af81475d65f344aa07698b24bbc75a12be1e24b11a8af2ce2501005fd04dd0` |
| 37 | requested | Base Sepolia | `0xb6172cc1fa9d3ab5f15c64770119b37d9a2a0175363079a8ba9a2d11437299c2` |
| 38 | opened | Lasna | `0x1cd350adc5031ab27aa4f9e1f8c459be73e2550ebb3cf19ce3324f914475f6ef` |
| 38 | requested | Base Sepolia | `0xdf9e764ec3168f72f5e951d1f7121327d33cbf8e7736b2eed9a0aa40018d5acc` |
| 39 | opened | Lasna | `0x718aa30ffd6c7fae4a8a1c3da0e7533c6b37e1535a3e07194fbd66c5f6a05530` |
| 39 | requested | Base Sepolia | `0xc1cffc30e5464d0e00486b4105ea12d9e50e8f52de34dd847675628659b18b27` |
| 40 | opened | Lasna | `0x7235c588d0f703d0002e901dab6e685aec6c6f3fec3ef0b5788bbda340116859` |
| 40 | requested | Base Sepolia | `0x7d061c19e8432e3c75ced461f1dc584bb3c8465dd216309426231c94e6e42b71` |
| 41 | opened | Lasna | `0x76a1fd1d006efd5da525d3d029b57f3fb7e8968a825f18c4c0c78e285d39f8cf` |
| 41 | requested | Base Sepolia | `0x618d9f2454a117ed3063a2036ea121e7844578ccadd816669e4c6dd0806d650e` |
| 42 | opened | Lasna | `0x3fe84831551c6127fa8a59f1c5018706c8cb0dab2fc68bb34e05ec6f6a7c1113` |
| 42 | requested | Base Sepolia | `0xa63f8df19d111b5cc7d2effe6584399ed25ed67e2eaa9758fb15ba8dac1d7612` |
| 43 | opened | Lasna | `0x3a0636371b152bb5d7a1bfe3a636d5fa25da311369e61a51e74c9acf17ab9eea` |
| 43 | requested | Base Sepolia | `0x413aec1c45939ce4e4b2c48d5fac342ba3c8d692b2ec2785440100f567efe2e4` |
| 44 | opened | Lasna | `0xd0510b9580ba39002b1277adc38371d2d10fba39b4b1913a27074af6d21bc81f` |
| 44 | requested | Base Sepolia | `0xbbb40200f1f7745a24710cde9749893e79e8bbd15c9065931efe31bfc3a0c53d` |
| 45 | opened | Lasna | `0xb7c772e765281953862d200624886c4b3f2f8e9e25beb7559f547e7c9fb1d2e9` |
| 45 | requested | Base Sepolia | `0x5ae7f8a09ae2f4fea4e7a262806e60ed9f412139b028222de4852bc95aefde42` |
| 46 | opened | Lasna | `0x3abb6258a170728572d0ca84674d52a40b833a3ae2858eadf4f80ab452882548` |
| 46 | requested | Base Sepolia | `0x54b19ff37ac619843a9960ee06362256e27841dd4611bcf6223def426f1afc5f` |
| 47 | opened | Lasna | `0x58ca9029bd64c3b106914f71b3d63da66b4a67ee6a69166e4d1b81219efd9e22` |
| 47 | requested | Base Sepolia | `0x0f8b18ffd6edcbc31c3ff3708d3d58908d6c4dcaaf7aca14c8ffa0371e3b988c` |
| 48 | opened | Lasna | `0x157a2842cfeedac8b71e6c82bf3d060a8196a4474fbaac2e645b6cdf1c436d8c` |
| 48 | requested | Base Sepolia | `0x7c5e07e6a532a7830b06409cae0a943d93271362305a4a8583e4f399462f79e4` |
| 49 | opened | Lasna | `0x804f06fefde72d320e1ea9b02e39bb630103084deb9d4a0368de7bdf9f472de5` |
| 49 | requested | Base Sepolia | `0x26a45c1f12471de51603240ba7ee66abf97f205c1b9b70eaf44b0c4b90a15748` |
| 50 | opened | Lasna | `0xf6bd9085618af997108a716d6e9dcb7cfe926770dd9919b5280dbd741b134a14` |
| 50 | requested | Base Sepolia | `0x4f85f22fa13777514ae752b91d9b6a37352498246258eef5b30c1c11babd8ccd` |
| 51 | opened | Lasna | `0xb147a3659ac3ff68e8f109ded91b74ad2ec23f2e369e09d554f25a28e93b7b89` |
| 51 | requested | Base Sepolia | `0x4520d4b3dd97f4397b7a9bcb41de46e1b6216288e852ae18bb43f9d9284fa9a5` |
| 52 | opened | Lasna | `0xeb9e88b603be7ee33a99d0d1ef775b5ce4882ec6d73ba8423c0cba9f93d8a7cf` |
| 52 | requested | Base Sepolia | `0x79e67176565b98344dee83f4524e899f4c0f171cda5012d0a083130c7496b740` |
| 53 | opened | Lasna | `0x2ce4c9b1fe4b72520536c28c3a693a7d33c16a9a831dae41b31c340d700c7796` |
| 53 | requested | Base Sepolia | `0x67bc50631cb33dc8c1daab8beb9f639882ca9d101655fd5bbdbe6248b183eeec` |
| 54 | opened | Lasna | `0x6fbbc79c8518149d35f11ddd07a43f75df1135b7f0f2631b52a6a6437613ea36` |
| 54 | requested | Base Sepolia | `0x06bc7ad8c176c4848eda087065d19bdadcd6a72438859f6ca0abbafc6aeed41f` |
| 55 | opened | Lasna | `0x71bee1ebf3d6855d8f3cbd5563bc1cbf30a180a82c17f7bc5b5a8a3b05238ddb` |
| 55 | requested | Base Sepolia | `0x965bc96c7db9bb3148cea593fe207ac0e106de257f94942cb950200933ab4042` |
| 56 | opened | Lasna | `0x0f2141529623d6ee9a1bca4cdb2633740d4c39e3c1cb8c723d7730ef67c73a10` |
| 56 | requested | Base Sepolia | `0x1d56078ea355a25484744356d32b098cb3a02d398d912211634eedf7691ffc23` |
| 57 | opened | Lasna | `0xa0839f370578fc53978476475377dc3f75baf550bd1307b7f9518ab099ab087a` |
| 57 | requested | Base Sepolia | `0x607620996966478c1002f1079c0ebb87f177284c49076b05b34886374448180c` |
| 58 | opened | Lasna | `0xbd2157b58bce6262ab4fafe646a3f7f65447f99529c56fd570e3d73a42215f26` |
| 58 | requested | Base Sepolia | `0x4016405c243cab20b2d5970209630e00590abe18815467e82ebc8b62d2d9b693` |
| 59 | opened | Lasna | `0xb7060e34f557ffb4ef41a28306f73dc3706cbc8720fe47f1a384c4d34434f5c3` |
| 59 | requested | Base Sepolia | `0x68b57aa8efad9051b2fb988db9625ed6940940b323e80b36bd66e8dd2e4854a0` |
| 60 | opened | Lasna | `0x7f5d2c11a412e722c23d3748bfe4fe9e887124174bbad8188baee5f6ff2609a9` |
| 60 | requested | Base Sepolia | `0x6d2cc6f2ebdac41eb9b438ff17346c7a95600c653069590bcc245856f216d057` |
| 61 | opened | Lasna | `0xb076e2c70a1f98886b15330c522d888953c9b2860ba5a9adbbbd387da0bc14b9` |
| 61 | requested | Base Sepolia | `0xc8b306896ef147964ef2bce0c7bd22be81f0ea9a9c14af5d24a165f7917e653c` |
| 62 | opened | Lasna | `0xbc75beb671583de40405a8f4a39aabc0a411068908a152fc4a95b6e42e43f9f7` |
| 62 | requested | Base Sepolia | `0xdf0a4dfa346002bb98185f03285fd1d079a217499a2ccafd2b9d3ddd27f92474` |
| 63 | opened | Lasna | `0x4a5005c479c9898f4418ba866cfeaac15f709fb5666a36a5a4520e4b79bd0660` |
| 63 | requested | Base Sepolia | `0xb667befa621bbbb7550bf9ab1792f81c5384a45ab680da6a5ca15943d6171b2e` |
| 64 | opened | Lasna | `0x12c72ff7605b32d73e301d7527e79bfff8c3afa35ae5a80ad9dbb0a427acd830` |
| 64 | requested | Base Sepolia | `0xf3c8e8b51c6c0a90b421860b1e2fb356a588e60b14aecdb7ad8c7190c092e340` |
| 65 | opened | Lasna | `0x3b19adfa3301eb1c3774e2bb0bf6cb061ed629576547f6dde328c001987da303` |
| 65 | requested | Base Sepolia | `0x480cd6ee35949ec372208614d94797d3dc1056e4eb2cd57788a073a42f3268e6` |
| 65 | posted | Base Sepolia | `0x04febd2c8f6a6fc0fef0361065fa5ce76138ba213f00607b0346a20b4678aeaf` |
| 65 | evaluated | Lasna | `0x52a0732c35b488fd42c5a0d9f7b8d40bf21445740fcfcff79e7d36d6a9502005` |
| 65 | noTrade | Lasna | `0x52a0732c35b488fd42c5a0d9f7b8d40bf21445740fcfcff79e7d36d6a9502005` |
| 66 | opened | Lasna | `0x789ab21f4dee02eb96a9ce8cb713e58c881fb8df58e6b8a3a0d334d8cea99588` |
| 66 | requested | Base Sepolia | `0x7d114ab4759171fcf66ad3363272ee9ee66379fcbae6b4b4dce12401fb485925` |
| 66 | posted | Base Sepolia | `0xd89b534c8cbac7c3d59bd45037a4ef0aff2fa6aafef91d081f630c068ebd3f41` |
| 66 | evaluated | Lasna | `0x07b3dfe9d7cb5293b5f9ae9ff1039f87682f0542f50bf813dd6a31731280fcbe` |
| 66 | noTrade | Lasna | `0x07b3dfe9d7cb5293b5f9ae9ff1039f87682f0542f50bf813dd6a31731280fcbe` |
| 67 | opened | Lasna | `0x49e0c083532f751488d6995c262cf0f3373a865a1e2f27cc0e24e68846498eee` |
| 67 | requested | Base Sepolia | `0x5a9c495cd0d0d22763210ca8fd7e94b16928d1e4c387d9951dd27fbaef3885c3` |
| 68 | opened | Lasna | `0x4c695d61c186c5cc97a337daf52c0d0d748ba803a4937fb2bdd11df1d49ea4d7` |
| 68 | requested | Base Sepolia | `0xe9ad3054d4d61dbaf898a577f038033d6f6c33e96adc8e9c9752d497c85d9a2c` |
| 69 | opened | Lasna | `0xb75586483d31837fcc421d725027f2ecd2b5fc84ba8e9b929c0eb9c5b46f3cf1` |
| 69 | requested | Base Sepolia | `0x412c58e64a2ca0bdf56bbd71047dfff1ede2b2c3684ec7344076fae87985ed71` |
| 70 | opened | Lasna | `0x587047f6884666c4895c1ddf75f6502a546550d537268e813ea84f08223caf80` |
| 70 | requested | Base Sepolia | `0xf0fda993630675244e15e05b692effdc66784d030a9d9815b4ec47dda36c4d75` |
| 71 | opened | Lasna | `0xf57e1bce7b2e597a9e93b0e4e441c47b0d9e874531952f27978ec603469517fb` |
| 71 | requested | Base Sepolia | `0x2f78ab87f55e20eb2cdf6ba367600a0e692f454aae0f6fe8f1b47d4297998e24` |
| 72 | opened | Lasna | `0xe013d3b9c4feb56993686612cd59612779c67528856de6ae175c30bd479b18c8` |
| 72 | requested | Base Sepolia | `0x2db14a8516f74ea2c11b17eff55ec1840ca9d215fa91818de4d35a102522625e` |
| 73 | opened | Lasna | `0x2139aafe14ab7514bc4f9425f896727d5cc531757baa38c9ada29903304fe090` |
| 73 | requested | Base Sepolia | `0x73af86126312a445a9a0a215593259b8d810089e33f521ae641f0abc350c0ede` |
| 74 | opened | Lasna | `0x41304b56d52fb2fa2d2d68048944ed8e378a7c3fc19dfc8d60e20154ecd3fd2c` |
| 74 | requested | Base Sepolia | `0x00f5b25a61fcd50a05575f5e0444284d75177ca729a91452f6543045975e8fbf` |
| 75 | opened | Lasna | `0x84b91e9f42a21fe0a1157bb6a8fe89fcf8e60b67312198f9c0865c9d4d3c3941` |
| 75 | requested | Base Sepolia | `0x8a8162867e8e5a0b6a603944d1afadb0e0fcecc6f1446290104cc67f581f858f` |
| 76 | opened | Lasna | `0x6175c024f839df0b780a2c3d184aa44addfd4c3df58621a7c7bfb329bb98da5b` |
| 76 | requested | Base Sepolia | `0x5b662dac07783649e20c0d2eefbcd2d60cf2bb66cc774099948bbdd6cfe688de` |
| 77 | opened | Lasna | `0xf10373118c0d30bef4dd209e8aa7ae5066f59e91b5885dff5930d534e98f3a1c` |
| 77 | requested | Base Sepolia | `0x01a17acc3118b4ee5b17a5a1ed5217c980ae228dcf1b98eb5377be8d034d73c7` |
| 78 | opened | Lasna | `0x11e55e9fa71568d3934586ae28c5d82e3e855b7535222285c6f7ec3cafb4d43c` |
| 78 | requested | Base Sepolia | `0xf75f7c543669b6b8a81c0c3ec533dc899a80ea2494428ef42b2c46c6d7b5463b` |
| 79 | opened | Lasna | `0x412d3c4cc915b1242945831c95af41555f4631133ae88462b0ad0c467ebc3b46` |
| 79 | requested | Base Sepolia | `0xb8b9d054aa72a99b8fe1c56a4fb7a5e13cf7245b17a099714fc42615800b6991` |
| 80 | opened | Lasna | `0x52e146e82359d30ff4f7f93fa89d26e34b57a4f9a41287760764ca1d9c42e600` |
| 80 | requested | Base Sepolia | `0x0a0970276f9e6ef02234f54389e0ace21e469f4d290c8335f1e20e01aa4507be` |
| 81 | opened | Lasna | `0x77280e524ef3a34bcaf522f8e8b7d8c855c53267392803694ecae507bdaffa91` |
| 81 | requested | Base Sepolia | `0x14153fe40ff56665bdcd2237dd4cfa37321be065dcd383ffb3577d3adae7ce9a` |
| 82 | opened | Lasna | `0xf94d74691a799d14083720fbb7222fa95e4421dc49454693fd90403ae16b38f4` |
| 82 | requested | Base Sepolia | `0x38135b72c496f252a2268558157f391376a55189e0e635c71ad588428dacb886` |
| 83 | opened | Lasna | `0xb47aee1eb2afd23d8ed23d087b709546883162dad793cf03b94da7f0504a0403` |
| 83 | requested | Base Sepolia | `0x60fe970b96a612208fc82a148d392a412a0cc7cf050e8a0406fe438e2436d11f` |
| 84 | opened | Lasna | `0xafbccbc1a12830620b1b7493d0314f26f6fb9f6cd44908b8631140c0ff812dcd` |
| 84 | requested | Base Sepolia | `0x8e6c68a780c05815e8f98bbd963d86d83dfc21daa69f8df1f1401b79a8fcecf4` |
| 85 | opened | Lasna | `0x2fc902ceb97244a32e4802c6489b0872a1cdba5878b2086a59d4d0701c71a152` |
| 85 | requested | Base Sepolia | `0x8c0f476010e14e9128ebe03a891d80cf53365a6674cfa04682b46899071817a2` |
| 86 | opened | Lasna | `0xcb32b576064c79a4babbdc0cbd135a08d0610731f959c1b6d7a534237ad70e39` |
| 86 | requested | Base Sepolia | `0xfe5222273aad3d6b549255bd512487e5863591e0bef6e38241fb0647c592a682` |
| 87 | opened | Lasna | `0x9d92548b198deca6c36039c1aefe12626cfa3a17675d83c89346ffb4a7b99681` |
| 87 | requested | Base Sepolia | `0x05562071e6b34a6a1fdcc21e1bf9304c17bc43b822f17ddfac05ffa77f411199` |
| 88 | opened | Lasna | `0xc3919b629b7c15eacc1112b8d5aa95009122efefdb5fbec8b7f3c68c0a302dfa` |
| 88 | requested | Base Sepolia | `0x4ad92450dba88db59731e3ab74666dfcc08f09fd6f5902883751eab2f421c024` |
| 89 | opened | Lasna | `0x6425b3f0741c0298cb668b1d9eec9a512298b0674a406aaca752e128ba26a022` |
| 89 | requested | Base Sepolia | `0xeec3c597291c1dd6bffa0e8e2b47826af13e5daa80b7e8375d7730e7ee7efd39` |
| 90 | opened | Lasna | `0x59b06b46428c80339d032047c07abda655f141c174b873ef970ecb07d52a6a17` |
| 90 | requested | Base Sepolia | `0x7ad2063aa5bcc564f440f4a1e4121a56877fc5cb8da6926bfaa7ea78a7c252a7` |
| 91 | opened | Lasna | `0x6b8a8c3cfa8d1474e187f8a6e32f3bb584936cdca903f7218b0de4e0a38dac67` |
| 91 | requested | Base Sepolia | `0x669490c23c5c7f5b4db0c43b15433a50afb1f86ab30740ee4e597baad6a3cb93` |
| 92 | opened | Lasna | `0x04b4c1384d4844fa98f05f524e3a7db6ae09c144a636961b804a58ccf8cbf204` |
| 92 | requested | Base Sepolia | `0xb590e6d7d03677cc778f2a8219e57e1141f17bdc72525c9735d0b5c8abc70bb7` |
| 93 | opened | Lasna | `0x1fb995212840da15009795ecc69e058f804b3d0bab9d6e51e386f219aefe8ead` |
| 93 | requested | Base Sepolia | `0x70423ab7b14ee5df2d227784b2cd8b2027e67c638dcd068cd0d45505ddbccb3f` |
| 94 | opened | Lasna | `0x77616d24906f986f5fc96fc65f260c12dba72b8f900336e9dea70a8524e6c087` |
| 94 | requested | Base Sepolia | `0xcc3834e48f51a6eaf40ba53be5509a8aa44b64b6b70e06eecbf692ccd4c1d550` |
| 95 | opened | Lasna | `0x46a4cdd40584923ad176b10a44f4d23ac5686322806391ced92bacc7b78ede2d` |
| 95 | requested | Base Sepolia | `0xc9729669fec42c4f7814907a237b130d2f27b19c75d7a51e1baa13df5cb2aa55` |
| 96 | opened | Lasna | `0xa5f2ee58cd0b5d83b3896214efe404c053385f7da03771914b30ee62d695e682` |
| 96 | requested | Base Sepolia | `0x90fbecca084136d6a5624f3ca675f8e05cc0ef80a62221b91b485d3b395d21b7` |
| 97 | opened | Lasna | `0x6dc5c475a4aac7f04f5a7cd1846b693f9feb9ec28715f8bddc4efc29c52e83f0` |
| 97 | requested | Base Sepolia | `0x920e1bf3350e22c55b0a56e9657ab01d57086ece7e02267e4f30206ffd56699f` |
| 98 | opened | Lasna | `0xc4c1c6e29ac77dd78df283b0aef432d6f5545abb63ec94633403a512fb9e512f` |
| 98 | requested | Base Sepolia | `0xb5abb7975222df89a6bc75a6781b71d7b2fbaebfcb40590018fb8ee1c9d3d7fc` |
| 99 | opened | Lasna | `0xb443913872d1884f0238e243b8ea35a99d4125bee02e32a6beb4f4f72055197a` |
| 99 | requested | Base Sepolia | `0xb7fef7e74c922e8f973c9f858254cd1a4ffbbe260167c37a4e309452c837bd6b` |
| 100 | opened | Lasna | `0xea46dec1c0d8c37da1ff70c6843a1625ca9e3b68e56f07fb9cd231c3857f2162` |
| 100 | requested | Base Sepolia | `0x7fb444fefe5ba8d1a3f1fb54a4e7b76a03f083721f28c4379828fcc53634cd24` |
| 101 | opened | Lasna | `0xcfe88c7f73c4a4de8935fc689cc363219b9b4845877e2002809ae42395021030` |
| 101 | requested | Base Sepolia | `0x42f6205451af288357409c3e92bfb0a2784f1403be08370883d035bf0ba85fe8` |
| 102 | opened | Lasna | `0xeabfbe4cff21e92d478a802eb2130078af03bb7eb61d6d70d683f0d4115b9dbc` |
| 102 | requested | Base Sepolia | `0x2b94531a0ce97924e3568f31c923763f1d051499202b272491266aa984d433e3` |
| 103 | opened | Lasna | `0xc4c89a72d54edde8eb05d65b4e71d6c3d7b496cba9fa7296bea65913f1b576b3` |
| 103 | requested | Base Sepolia | `0x81561530aaa5b63b215bfa6d3ed6f1ccef6050498a7c6226d0d97c5a0b04f2ee` |
| 104 | opened | Lasna | `0x97cc30d89ed3685d1d5ddd45e01d65bb08727ea13a86746748cf497c89c5afec` |
| 104 | requested | Base Sepolia | `0x8fbbeb4b3a6a92a238628c701db6f3ddc830e6aa2ea9b273270a6b0fc9945843` |
| 105 | opened | Lasna | `0xac9f7159a6f5b805e7db2a94b8aa0260e3a6b41716339305d8520d2e10995aa9` |
| 105 | requested | Base Sepolia | `0x671a4cd54feee369cdaf814f2629c542873845261b20901e57119faf0eaa0f0f` |
| 106 | opened | Lasna | `0x012bdbd3ee59e35b6ecf783165f1f15b75e4ef55208825c080bee73e66e453eb` |
| 106 | requested | Base Sepolia | `0x3c809015f15e4478d7fea099c5710fa7606088a0937a237dd68c83548e6e7a35` |
| 107 | opened | Lasna | `0x675a5b3a27f38de506143233d0eef709617e60f924cc57ee17859ce7a03fff5d` |
| 107 | requested | Base Sepolia | `0x9995312bddb529b8790949b022e92e1aded20b34404ad5b19a35923fed02f12a` |
| 108 | opened | Lasna | `0x10a7fe28a8948e59ba014bd577ecd9e7598c1907a6ddff3ffb09a694d1d14de6` |
| 108 | requested | Base Sepolia | `0xa39c7570a4d7e5a467bf639132b65e311691313370e7c066fb1b6b6b7c75bff4` |
| 109 | opened | Lasna | `0xa480ba2fb856765cb2dcb2043a40b0f5fadc320a8077d86d76b886864b47f6be` |
| 109 | requested | Base Sepolia | `0xb37253dd76d63849687456bfd09aca368813313586b890399c49f786ad79d5c9` |
| 110 | opened | Lasna | `0xb259b6ae01071e45d319e9bbd022ae52fc12633796ffc5cce5b0819d3c8ea6cb` |
| 110 | requested | Base Sepolia | `0x2284d14d4a721ab64854477a178421c104c094a4ccb3b5b204958b3ec355bab1` |
| 111 | opened | Lasna | `0x8511c9adfb2b16d8cde01a51077ecc0e79f85c556a81954e9892763542a362c7` |
| 111 | requested | Base Sepolia | `0x98d1f9bb019a3c6a2ac0428afc38a09a63774a5eed4ac2e57fc48d8c1ade7234` |
| 112 | opened | Lasna | `0xefa0ca8e0643605e85101f573baf2cf266f82f358ba79f1cfb9ec04795dd2e06` |
| 112 | requested | Base Sepolia | `0xe0a1112f69c08c636382a677e64a707138a580fd6a10bbe5e25f9b365a9c0205` |
| 113 | opened | Lasna | `0x9a806129f9bcfe5f9ef084c0f77b53ff0c00b5abe4228ec3a78f722b9919343b` |
| 113 | requested | Base Sepolia | `0x839b63c7ef9309cecd0d833066ff17535e9957c10824bdb156fa150c163a46ff` |
| 114 | opened | Lasna | `0x569d78d0fc86044843f57eca4bf997e98d1adc88a425ff63e57489cda8760324` |
| 114 | requested | Base Sepolia | `0x665a6e49f319b0d29064ba24c36188ee038b6d3b4f1139fb012640e9c79e1c61` |
| 115 | opened | Lasna | `0xa93f8ecd6d69623e83450b653f5f7cdbaf44fbe3b840819e1b34235a20b7cf47` |
| 115 | requested | Base Sepolia | `0xddcc0daf38edd123667408c8c59560309fae64d5b5595f0dd69619f21af74443` |
| 116 | opened | Lasna | `0x918827cf0f71425abc9e3a2a87427b64008747cea9aa8723b8f8129e56119d0f` |
| 116 | requested | Base Sepolia | `0x9f03e882500514e85038c7037dfca9b037f6b754124addeb10bb1feb8e2a3691` |
| 117 | opened | Lasna | `0x94e5ea42ea12647ebc8170711baf1482997dbe320745ae32e367d8a12a69057e` |
| 117 | requested | Base Sepolia | `0xb248cdfc24bb9e3cf8dd1df2a960211b54ec3a7b421b83aafe4d80fbf2c71e80` |
| 118 | opened | Lasna | `0x4a9b5fe301729a68218e41f467ebc63bfe2bec492e3bb33d1348f93630e601df` |
| 118 | requested | Base Sepolia | `0xb7edb757fb273838b7363083e2f39034bed0d3eb16fef06a7bbada8152cc1447` |
| 119 | opened | Lasna | `0x989d9f696d27e415adbe0857f91b808aa6faf9ef9ecc737da6bd9d1ccaac998d` |
| 119 | requested | Base Sepolia | `0xd3e8b3abd31c3b479d0fae20f9c1349867dd548ed690e304122d40200e9fbc83` |
| 120 | opened | Lasna | `0x95d57ca682465a30e8a9fc428c8f93e75af7df3ef4a727c124196d974b5b4c09` |
| 120 | requested | Base Sepolia | `0xe4ec36d06c63b9110a90ead5975cc63127f6d78105471500c8323b47d419912f` |
| 121 | opened | Lasna | `0x17eea49369f05b30931acfe2fa95ed1f67ba46611b5da33c5efd2613f0596d84` |
| 121 | requested | Base Sepolia | `0x53382d91baa4e0b0a13ef0c4575694e1b92239694fff37437a588bf0156fbfff` |
| 122 | opened | Lasna | `0xa95d2bd1bc27268f490d9f9fbea231e352c2db751046e491f7450ed5d2ba085e` |
| 122 | requested | Base Sepolia | `0xf67ded76066beb2b7d6fc6c605da5fc83902427e24400feab6d23070f47aaf83` |
| 123 | opened | Lasna | `0x22d7a3709bc673688f1705dac3ca21448b34c303157acfb1fb0b6d55cc039123` |
| 123 | requested | Base Sepolia | `0xc4036c2178568296ca8a61cb9c2a0adbeb8a3ef8e291d06c9e0b18e735eeb841` |
| 124 | opened | Lasna | `0x5aa30e140dff9d1441f8465ff7c787971b73e7bde1b6036341264741b1ce8eb7` |
| 124 | requested | Base Sepolia | `0xb18405335bdd75bcdd83b8903f4748b9016b8355ece7a6fddd36d96873492d70` |
| 125 | opened | Lasna | `0xb594f8d4388c73b8e90b328cc3d47ad4058a1e8363e54e1e61d1a0a0af4ecdae` |
| 125 | requested | Base Sepolia | `0xf47067fbad1c8912167a473421bbf298ccf0c590b17f6d03489a6cc704445444` |
| 126 | opened | Lasna | `0x5735e0fb3c94e0497bedbdbb3498eae9bf6c6449006af78ff98f289c04c2c6d3` |
| 126 | requested | Base Sepolia | `0x91444a85174142f3707f9bc1765e172a0d3cb92aaa7879bff4edc9d4b111460e` |
| 127 | opened | Lasna | `0xbf476b400087aa8e69f75541e8eb3238e8a33b2e690323a2aa67e569741514a3` |
| 127 | requested | Base Sepolia | `0x682d5fcd902bac87deed23bd751fc8448b01f518f6d2a8f60772489385c22771` |
| 128 | opened | Lasna | `0xa26af30035822a509801898be46b6e9b88eb781f6447ac6cc922bedd40e7fcdf` |
| 128 | requested | Base Sepolia | `0x360f077568a89952606257c7a19db5d216599b6616179b23c3aa4ceacd984f3a` |
| 129 | opened | Lasna | `0xdea9b8cea9dd3b6825939ba891142d524350b78edfc6b08dbe5f079e426a1c65` |
| 129 | requested | Base Sepolia | `0x9efe02482b94150ea2d3abbcd7d4cd0ca7c63877102686fa3a6bcd8db3585700` |
| 130 | opened | Lasna | `0x81c3e1d3eaa19f9ef48bd66826eba28489ddb0f00d6d29e36037bcfc49c28d5c` |
| 130 | requested | Base Sepolia | `0x1101431c50391ed4e0bbd2835d804fcd5eb5fcfbff733a423700d422ca49cf62` |
| 131 | opened | Lasna | `0x07318e45d32e2368c7e870acb022096d7c7301bee91b6a248c0f50a15ac90125` |
| 131 | requested | Base Sepolia | `0xd7326bd104ff89a3a60c3e55fd754524708ec6f46c96f5d3e458a4452d220928` |
| 132 | opened | Lasna | `0xc6f142191f19ad6a92b7ddb1d5e3b284cf89ede0a4d49dc0741a2877118f590e` |
| 132 | requested | Base Sepolia | `0x17adde375359d9e59b1f3e2cd9b4887cb16714429ab2e7c043fff7e905db7820` |
| 133 | opened | Lasna | `0x3d06c6e72eb42d446a3ca1441f8905341735d2216dfe1aa0382b9e8fc8066c6b` |
| 133 | requested | Base Sepolia | `0x8301f736d04bfffb19e29949bf04f82c03fa7e5a8574ec1c7002f370f6b544fa` |
| 134 | opened | Lasna | `0xd5712f1b06f5ace7880d3915ddca6f4d6eaf74ab35c6f4da1f84caaa4e457061` |
| 134 | requested | Base Sepolia | `0x4ad4d8edff6a559bbddf67f029de998c31e63790b93b1d6c45a54f26ccba415b` |
| 135 | opened | Lasna | `0x2ea221cc80d84f221fa3bfec9311bd2512df6979a2e60b29853f18471e33398c` |
| 135 | requested | Base Sepolia | `0xc518cd4b684865f7836236f9bf2e84240920cf1a13b6bb1b4fcd815ed4d233fb` |
| 135 | posted | Base Sepolia | `0x72deb41966af262e801ecb9a16f78e4c1f838c703ca8250fea27053494c4b104` |
| 135 | evaluated | Lasna | `0x3ba65a00db8136fa26ac8b705d9788965c92c8e33011ba1f2a0956ec546a7715` |
| 135 | noTrade | Lasna | `0x3ba65a00db8136fa26ac8b705d9788965c92c8e33011ba1f2a0956ec546a7715` |
| 136 | opened | Lasna | `0x18f384db6006f1a37495748a7f0962133c77848beaa21885ac71272923952b61` |
| 136 | requested | Base Sepolia | `0x24c6809939ef7670ddf096de703f62e198c6b32923e3913987bb68e8c3be2549` |
| 136 | posted | Base Sepolia | `0xc9feb5e0914cb8254957e7560e402b7f38b176dcb9629b94302e82042324d7d1` |
| 136 | evaluated | Lasna | `0x762b05d39022e5a2f88b0b053addec994f2cd1ccde0f3bc05aaf0c748e3fd7b3` |
| 136 | noTrade | Lasna | `0x762b05d39022e5a2f88b0b053addec994f2cd1ccde0f3bc05aaf0c748e3fd7b3` |
| 137 | opened | Lasna | `0x119c8a25cd55387174d1e4fc56aeb059d476c207c93b364e5bb2f8b33f5c8c8e` |
| 137 | requested | Base Sepolia | `0xaf021d66c0b20ee6c6a264fd246bf376930279bbd73fa4d64b08b29399727c4c` |
| 137 | posted | Base Sepolia | `0x92eac75b7b12f709ccb9797e3ba16e521b9be427b2a55f00e9965aa337b39742` |
| 137 | evaluated | Lasna | `0x5acbcdc8d2bf5dcbf54f133e8d20eae16c952e1c38cd6ed4a6f582fa7d877cba` |
| 137 | noTrade | Lasna | `0x5acbcdc8d2bf5dcbf54f133e8d20eae16c952e1c38cd6ed4a6f582fa7d877cba` |
| 138 | opened | Lasna | `0x053b754c8b6a9406f11714fd906add04e677c03f3510f2a3a41aa1e26e75e98c` |
| 138 | requested | Base Sepolia | `0xd2010fb497a4913acf320aec3af41e766d938b93ac8b414f6643f82d11e1c730` |
| 139 | opened | Lasna | `0x5118b7bcae964bdb0f0016879df630e1180af70a1b723e4f890e102f19eb1f43` |
| 139 | requested | Base Sepolia | `0x3185394e691abdd7a62d757f573679feff34d518d97dca16d7fade353a91dd2b` |
| 140 | opened | Lasna | `0x16738c52803e9e8d9b1f8846e5925b06faba82f8f63099d95c7c9a7061ab5156` |
| 140 | requested | Base Sepolia | `0x5295b8e9da3077e009cf3cb73d3a16a208d1199ad0d03c6ae00bb1ffd91bfb09` |
| 141 | opened | Lasna | `0x3b8d57b9ab6cd7f5f84d5f990aa3ec43add2bba8829af2f9a8c4f63743e8c361` |
| 141 | requested | Base Sepolia | `0xde2893f2f28018a949eab99fde30fc3908e544e009c3422fe8f0f342e1d96acd` |
| 142 | opened | Lasna | `0x3a46205ceab6b555d144faaa51daac2ec8de024db68f6ef26f1857f7d69d6275` |
| 142 | requested | Base Sepolia | `0xe8b197448754983b7658243c29010881eb0be489efab55ad3a935458017c587f` |
| 143 | opened | Lasna | `0x9b1ef07851ddce0d0e2d8cc09648b124ae3f27cc9cd120ce09d0810faee445fb` |
| 143 | requested | Base Sepolia | `0x2f3c62b517bbf2f41adddd520cdd01b18af38e8c68224acfe0e3c29a8fdf11b6` |
| 143 | posted | Base Sepolia | `0xe23bf01b77fc1a6ee6c1fddfb6981100e98d9b93eba5f019e2b6435fcae41f45` |
| 143 | evaluated | Lasna | `0xfa76a344df6333692412c0fe0ba72988dd457a20673286df553019e5089b8323` |
| 143 | noTrade | Lasna | `0xfa76a344df6333692412c0fe0ba72988dd457a20673286df553019e5089b8323` |
| 144 | opened | Lasna | `0x9ee6040b354865f1c0609e2649d7a5138a5cf6a7ac830b75e3dce5506803df0e` |
| 144 | requested | Base Sepolia | `0x19db396219e56b3811d6b9b2354fee20f3fb057e3ca323bf4522d5c3f114894a` |
| 144 | posted | Base Sepolia | `0xb757cbe55e7b12783750065f85f594e9e951c5f1c56e9a64dc2617c5705edf13` |
| 144 | evaluated | Lasna | `0xb3146c0d0a35203b5ab66e22e7ab3fe86c7d2eb4b99f67d9d5d75ab279cb1142` |
| 144 | noTrade | Lasna | `0xb3146c0d0a35203b5ab66e22e7ab3fe86c7d2eb4b99f67d9d5d75ab279cb1142` |
| 145 | opened | Lasna | `0x652fc9d12b54c9db045a6093746ce01f45bc59dff8004d82584b0945bab2dce7` |
| 145 | requested | Base Sepolia | `0xd6b1a6afcb5b90701441d0a03c12cbb93cd96dd7a99c347c47878e21dfc96e45` |
| 145 | posted | Base Sepolia | `0x05b05fa00e66fef7a97c3d7aa5b6d7921ab949010692d626d23b29362b55b8d9` |
| 145 | evaluated | Lasna | `0x01b3d18a0668b46d405a0627b4be9f6b19bc5402fba98cfa002bde51fa1649ef` |
| 145 | noTrade | Lasna | `0x01b3d18a0668b46d405a0627b4be9f6b19bc5402fba98cfa002bde51fa1649ef` |
| 146 | opened | Lasna | `0xbb1936d7816b76cd36e2fe1bb8cddc09490d891ab3a7a76441d32e4ba457959a` |
| 146 | requested | Base Sepolia | `0xee247665b926e15a61a6482f5ed81e9347b400621f730f95d025c3d2e1af1067` |
| 146 | posted | Base Sepolia | `0xd69eb1a6ca2fe78275ca6a88391f049e2193495883c1ffb8478758d7a89cd6cd` |
| 146 | evaluated | Lasna | `0xbae045903363842bfd627ce039166b3a4677c77131d597d9322321add2d61d79` |
| 146 | noTrade | Lasna | `0xbae045903363842bfd627ce039166b3a4677c77131d597d9322321add2d61d79` |
| 147 | opened | Lasna | `0x93aaf6c1935a864c4396832c2dc76d4e4adeccbedfe26d6fdd280691f86ae74b` |
| 147 | requested | Base Sepolia | `0x73565b1779b748f24fc5ee5236bdd74d094e8f877c0d83d58b962a7df73827f4` |
| 147 | posted | Base Sepolia | `0xb30d858a7ca6ea03f5715698510467a1696f8fed8ddbbd246eba52c9194a3c09` |
| 147 | evaluated | Lasna | `0xc46c7e7a630c65eb2601bb79495a66970ed8745509ac98ea67cddd2d49f885d6` |
| 147 | noTrade | Lasna | `0xc46c7e7a630c65eb2601bb79495a66970ed8745509ac98ea67cddd2d49f885d6` |
| 148 | opened | Lasna | `0x405c64f369d630879ed994123393fb0f156481969a7a86e1361ec509e53fc3bf` |
| 148 | requested | Base Sepolia | `0x52ba6a8a88064d3ee10a09755ac3ed7028e3fdffc86b1d3dcd3ea2f02a10da70` |
| 148 | posted | Base Sepolia | `0xa75684acd104ff5aff4d4109ea11cdee047bd53dbd28d5c1215c5e29c167c147` |
| 148 | evaluated | Lasna | `0x473568ad1d35ca2d11f6e9827e229b0824c1ec4c7e774900440ae5638984ca95` |
| 148 | noTrade | Lasna | `0x473568ad1d35ca2d11f6e9827e229b0824c1ec4c7e774900440ae5638984ca95` |
| 149 | opened | Lasna | `0x2d0f756ccdfd0b89163957f1ee5f0ef542cbcbed7c6f1421d4c32a31694a085b` |
| 149 | requested | Base Sepolia | `0xf4e083123b17fc6f482a57d5b7e073dcd0591cf7c8abc11d82e685f85f423b14` |
| 149 | posted | Base Sepolia | `0x4bf6e87c7ce704acd5607ddfe285cbbbffe4d3f04f59888a35d4720ae6fc8bf9` |
| 149 | evaluated | Lasna | `0xfdc402482333dda9ef2c2980df14c84178f37f5c4c2386d06085b6bca1a4cbe5` |
| 149 | noTrade | Lasna | `0xfdc402482333dda9ef2c2980df14c84178f37f5c4c2386d06085b6bca1a4cbe5` |
| 150 | opened | Lasna | `0x8457a16aa3a3402a4ac152b4577f72cb984faecd3ae56af6f8583fb6915bac2e` |
| 150 | requested | Base Sepolia | `0x12a7f9c6e5912953898b20cf2667c08903fa0d5c100eaf478fd318fcfedccd83` |
| 150 | posted | Base Sepolia | `0x74f6553bbff8be1c675e6718c10e850fd8d68e2786364d3343a1c6b8d9159e94` |
| 150 | evaluated | Lasna | `0xc074b59a5433657386ad38fab7128477e73e00e89fa57283b7b4f324cb540417` |
| 150 | noTrade | Lasna | `0xc074b59a5433657386ad38fab7128477e73e00e89fa57283b7b4f324cb540417` |
| 151 | opened | Lasna | `0x77628fee857d5fb6468e04d78f794d2762d3285e184e7987c2f34c9bfc3da45c` |
| 151 | requested | Base Sepolia | `0x0715e02894ae110d6dce010f96e6e9b88494afb3cc16b6decc46a436c7608a29` |
| 151 | posted | Base Sepolia | `0x95239c8ca084776b90fd93de1696dcc843796a987075c7a999b591d143787991` |
| 151 | evaluated | Lasna | `0x644fe1efb3eff3e17acd3b565a9ceadc9185b906effc488eac9c79651e500fe9` |
| 151 | noTrade | Lasna | `0x644fe1efb3eff3e17acd3b565a9ceadc9185b906effc488eac9c79651e500fe9` |
| 152 | opened | Lasna | `0xcc496127b12a51cd7358b4a4d2c3dd5e7f2468e89f00499d611eb5a1c178ca6b` |
| 152 | requested | Base Sepolia | `0x07cd0f180c2585631cfb05baa1a910d463eb6f450e282968fc64af20f612805c` |
| 152 | posted | Base Sepolia | `0x3410820742e4f23992f4c5c05b8e507a7d8fac4d7ca94afa43b59cd8c7278f2d` |
| 152 | evaluated | Lasna | `0x8d52b12d771b2c69a0b1d4ac62fb2cddddf7307ec02d20a4fb0526093661363d` |
| 152 | noTrade | Lasna | `0x8d52b12d771b2c69a0b1d4ac62fb2cddddf7307ec02d20a4fb0526093661363d` |
| 153 | opened | Lasna | `0x1f3aafb069ee8d314630a25004e6ac4bdf7c86cbf58cdf33d467cf7b8ed9fb0d` |
| 153 | requested | Base Sepolia | `0xa3fc727de60e53ecf66bf1538c41dc48a58d03f419c562f37155ca90c22a5dba` |
| 153 | posted | Base Sepolia | `0xc202ebe4e173b26406c7d1dfc2cfc9384ae8c72aeb348616a71817889c8111e7` |
| 153 | evaluated | Lasna | `0x60263c7c4ecfdfb4861fce685e8e8a6679a363216b3a66ed3efe29fbb6c0c73e` |
| 153 | noTrade | Lasna | `0x60263c7c4ecfdfb4861fce685e8e8a6679a363216b3a66ed3efe29fbb6c0c73e` |
| 154 | opened | Lasna | `0x6ba6cf27936044766c6ed36f7b5e785e4f3ecbb29455951dbcffcad9eae30f87` |
| 154 | requested | Base Sepolia | `0xf02d3b766918ddca8bf4e9278fae50b5f05282ec6534c460ee7b04f9865bae8a` |
| 154 | posted | Base Sepolia | `0x5bb73900524509a2ad3a0a2c02c44008546370c4f040bcdb78ff9b72f60123bd` |
| 154 | evaluated | Lasna | `0x577642965643f82aa1d41913451738bafe68328342a01713f643ed74f4d0ea5b` |
| 154 | noTrade | Lasna | `0x577642965643f82aa1d41913451738bafe68328342a01713f643ed74f4d0ea5b` |
| 155 | opened | Lasna | `0xa7cbfd7abdfe960c3a0f5e0eaec2c192e38d196a2d8860025f4af2483cdd438f` |
| 155 | requested | Base Sepolia | `0x029f4dfed9e10db0aeee81023f0cfc645bf1847c2564b7a009a7f0a5ab17bbd7` |
| 155 | posted | Base Sepolia | `0xdad3f34a6d8528bd42f3fe5821e39de590e12338ba2430d7d04c1b4c86c9a4eb` |
| 155 | evaluated | Lasna | `0xd0fbbe6b97e9d96257e9501f9b2c82b46e78fdc540a887b2f4ae954c83c0377b` |
| 155 | noTrade | Lasna | `0xd0fbbe6b97e9d96257e9501f9b2c82b46e78fdc540a887b2f4ae954c83c0377b` |
| 156 | opened | Lasna | `0xf60f81a9b029a7309f9e9aefff1b452b9d05b823e785649527270c3db35c9d87` |
| 156 | requested | Base Sepolia | `0x30c812b8825c726bca42b6bde85af3c864c810333010e16df66279320c666708` |
| 156 | posted | Base Sepolia | `0x255f410dc9024a57c4e29b6f5cfaf2faaeed47f89ed8acd9945ab2ce1e05184c` |
| 156 | evaluated | Lasna | `0xf5e040688bc1717cb443fa5c42985a1da0ed372d43bca5b3d6be6878b37f3e8f` |
| 156 | noTrade | Lasna | `0xf5e040688bc1717cb443fa5c42985a1da0ed372d43bca5b3d6be6878b37f3e8f` |
| 157 | opened | Lasna | `0x444c16612504a35ff8754c83e51e7c945d50564a17c3c18abeac63cd50e5a4c9` |
| 157 | requested | Base Sepolia | `0x29d18139d158aed0ed71e0f117c5475300dbf2a293161edc706a090631b0f6a2` |
| 158 | opened | Lasna | `0x48892ca06523042546d7d32210d4612f372975d18d4670ec09499a624603fcf5` |
| 158 | requested | Base Sepolia | `0x1d05ccb169f7fc92dfb2f49d8eca73ea42bdec0d2d8a86eeb9fd27082b1e6df2` |
| 159 | opened | Lasna | `0x1959668f0d2d5be714f42d3b748eb36cbba728a4a66faf149101f05f2f97d4bd` |
| 159 | requested | Base Sepolia | `0xf42d316771e7b0c4bd5f7fa0e0e88295e356da6ec7024dca351572671097bf47` |
| 160 | opened | Lasna | `0x8f12acddef130a9b2bddcae5d12900cc5811b5377285b842861f0e1b1386d095` |
| 160 | requested | Base Sepolia | `0x6d0e20468d7dfbd076d4379f19a0e86b06335e05985d477d9ed0d5b6479269df` |
| 160 | posted | Base Sepolia | `0xe06e4f1cd8c58763b1a0ed938636ba59accf5ca871dd408f61251dacf1968e95` |
| 160 | rejected | Lasna | `0x6fe3c868b3f278d513a837936c6fb51506b4119321706eb42ad75eadc1c98dba` |
| 161 | opened | Lasna | `0xc959563befb8763d805e3f32db3ba024315b2210d70cb3558d2f9c10eed48d3f` |
| 161 | requested | Base Sepolia | `0xcd540f6c4de9764a421b386affb0e035ca20098fc9a18bbff159ac6e1a53491b` |
| 162 | opened | Lasna | `0x0da11cf648174b7327ba671502aecd3e9f03759677b129a7b50f52f2c7a5a4d9` |
| 162 | requested | Base Sepolia | `0xde054ee93311db3a7818de778f21fda9467dfda680eb3d783977065acf7a6496` |
| 163 | opened | Lasna | `0x97336dc0f4303c132f67da147fa2640ab84e4e8055e05fb6dae55815bbbef5d6` |
| 163 | requested | Base Sepolia | `0x0cd31a225f458dd88e3bd674b87ae563502ec0255fb17fe78b52b6de9f367655` |
| 164 | opened | Lasna | `0x92525175209eb28a0f42fce5ed8afff8f1f182584c1b91ffbd09de555e74b431` |
| 164 | requested | Base Sepolia | `0x71a43935b3354295cc487a657c9a295ff9f7033264e202af05aeef6bdf0e34c9` |
| 165 | opened | Lasna | `0xb6da4d26f30eb40e7cb376f225b58ca3c2814761ef1b7d95eda665168878abb6` |
| 165 | requested | Base Sepolia | `0x0b4848efffcb8d058f32bab659993d13a42af212f2f748388653935c973dca24` |
| 166 | opened | Lasna | `0x51b3600155c6a02e9e9fa6f3caf96b20dd8f481a775d06f9f4e532a821cab0ad` |
| 166 | requested | Base Sepolia | `0x9a55b26314227bace090766ea823b3989c9a15c9849af45366425c402564a093` |
| 167 | opened | Lasna | `0x78ce1df8784f38f094406956dd37a5e25422f48b56062de50a78af9f17692820` |
| 167 | requested | Base Sepolia | `0x07bf6b92ba6642e41e15d249afc9f4e9cefcdc2d98cc33919d2d1fd9c8d2215b` |
| 168 | opened | Lasna | `0x2112acd4ad9525c023f6639ce8f8751331cc51c62df4c9d32a57b62c4cc5c6bc` |
| 168 | requested | Base Sepolia | `0xae5ea399570509edbf9373e36d46dc2715eb45c51633d2a6eab3b72b4c189aea` |
| 169 | opened | Lasna | `0x3ae7e7b8fd9aa7ddeba7ececc5990c027d7e9327059b220bc6ef10729274b7e5` |
| 169 | requested | Base Sepolia | `0x2a51f829101036b68c18ce98ae441ec535e752b9a8ba7c7c016d46b373b39db0` |
| 170 | opened | Lasna | `0x5f4a61019e8727770060402f9b94fd71f11250bc21b6bbc85dffd90348734467` |
| 170 | requested | Base Sepolia | `0xabb739631f3f044eaac2f254264b10fec500e8521fa01aa47d8d63fb73f63436` |
| 171 | opened | Lasna | `0x5df5c7bdde2848d54531990c186a1e9c935758a98d4844fcf68c48b55e843bae` |
| 171 | requested | Base Sepolia | `0xc28886755f2034cf64e484f8c3e2bbd32bd4b2a2f54b3f130dad3ab17e25e771` |
| 172 | opened | Lasna | `0x217614123d06730315c1ea525a085c638249af48d2a73d732bd1c311ce34e0ba` |
| 172 | requested | Base Sepolia | `0x71efc19da4e83fd3c512dc1fac2fd89285e13886a333f2c9534627ce223cd992` |
| 173 | opened | Lasna | `0x1e984de3154187e2934429b05611b8804754c82aa48357af824646ae2feb2c7d` |
| 173 | requested | Base Sepolia | `0x1fd8ea79cac9121fabadd1fa0b3f391036d72980c103375568ab267f9dc7b043` |
| 174 | opened | Lasna | `0x2797312f111d1c97e2521cd6aca1404ad4553bae115cfccf8c7461fbf822f5e2` |
| 174 | requested | Base Sepolia | `0x864d249e61c10c6b2afd5f7b90fc1cb68e1099dca059612f937522a66a84fec9` |
| 175 | opened | Lasna | `0x58ff773946e281639ce448c54ab48738429e1ddb79e2100ffb04df682e305af8` |
| 175 | requested | Base Sepolia | `0x3d626112d906c4423ec9795318d75d3ed4c8a0c7c0645b165763e1b67c39f46a` |
| 176 | opened | Lasna | `0x2e645005d72d8f388d1423f20b808756b7c2904bbba4642aa469ecc3352de0f2` |
| 176 | requested | Base Sepolia | `0xcd15f3c05e5ec5caea37bbd4e4ba020a87713217c5d529761bf71107d4c1606f` |
| 177 | opened | Lasna | `0x54420fe9eed12d0d63b95e1c50795a6e7466ae92a261d71166ecb6640d5845d3` |
| 177 | requested | Base Sepolia | `0x47d7c8ab385e45aa8e60a8e596e7e9252cbf6bc8acb2a727996748c4cf7b63cd` |
| 178 | opened | Lasna | `0x403e6dd3dc12045e9fd78b3042a4162b87a97c58d4facf5d6c75263a90d94c6a` |
| 178 | requested | Base Sepolia | `0xfabc141397d510a3e354eedd29ae8ddddc4c458b7f2e71ab39da0a27ca5c5435` |
| 178 | posted | Base Sepolia | `0x38945245dc4cdc8667f8020ebae05b163c1501f9018b469fd7ecc757bbb4a379` |
| 178 | rejected | Lasna | `0xe53bb5a20ea22e6e4194bdc9ab544d69236ad1f7781c4f700acc8f6de92df6d7` |
| 179 | opened | Lasna | `0x962262697e4d90cc9669d749037b9d0d98084d151de13e2b2f162e693b901dae` |
| 179 | requested | Base Sepolia | `0xdb76a2bf5432c483a03c9be7a3401e5b0521d57baedb8fbca306a7d3c1d3ea83` |
| 179 | posted | Base Sepolia | `0x5a27c15c637578e1c4f501f883635f78a3b8afe69654fb8764984eaf65605162` |
| 179 | evaluated | Lasna | `0x0823dd43003e5aef2cb034c0811d72d1f5bbc78ed57e6bca570d1a75aa4fb649` |
| 179 | noTrade | Lasna | `0x0823dd43003e5aef2cb034c0811d72d1f5bbc78ed57e6bca570d1a75aa4fb649` |
| 180 | opened | Lasna | `0x514de7a873d7dca7fe58c5590bb8e38b06632753300fde8e34c174e02663314a` |
| 180 | requested | Base Sepolia | `0xb2465520a18706a7f6cc7a9caa9eae651e008c310106951a48fceb49626533cb` |
| 180 | posted | Base Sepolia | `0xde89b800e92eab410b75f511b3c0a6a3f044345353957a7d21ff5c5ecb739d3a` |
| 180 | evaluated | Lasna | `0x36b5f19ad18757c09294be5ae4d6dfffd5a097d7322dcff30ff5daf1f9e96542` |
| 180 | noTrade | Lasna | `0x36b5f19ad18757c09294be5ae4d6dfffd5a097d7322dcff30ff5daf1f9e96542` |
| 181 | opened | Lasna | `0x4c44aafb9d5a61a0d3763bbc32ef66da5cf59a91e60eae0c134d9a8813cbacd0` |
| 181 | requested | Base Sepolia | `0x1b33d709943bbf76dfdfb757ec9bc0c061e4ebc6330b2dd5e4f03a4e1844c658` |
| 181 | posted | Base Sepolia | `0xed4e5aa2f979e5ad52c44cc09f553f84959b71ab64145e34499f73fc59fd937a` |
| 181 | evaluated | Lasna | `0x52d4a66865cf12258ac58bf3f60e53caf040f2ed69ee9e28424cdb195f6a9f7f` |
| 181 | noTrade | Lasna | `0x52d4a66865cf12258ac58bf3f60e53caf040f2ed69ee9e28424cdb195f6a9f7f` |
| 182 | opened | Lasna | `0xe4dc44bbcf24309c17fea505da705ecb3d66da64fb4835b5c73ed14990888ec1` |
| 182 | requested | Base Sepolia | `0xebd3073e41105a35461d18f847a689ce75e8143939fd2b656a2c92dd11139924` |
| 182 | posted | Base Sepolia | `0xa4ee23a90f6bfdc765558115554e0b36e30ab8a17819041be3fe2c38e05de29a` |
| 182 | evaluated | Lasna | `0x5155b05647968c03b8751f7364608b0327e753c8d96572820f9dc1dae409b8c4` |
| 182 | noTrade | Lasna | `0x5155b05647968c03b8751f7364608b0327e753c8d96572820f9dc1dae409b8c4` |
| 183 | opened | Lasna | `0x568c96d0dcfc10a0aea4101cb1b46c47d96d7a86a9ef7d3953121391fd14b996` |
| 183 | requested | Base Sepolia | `0x4bd53577a012fdc4560fa2b4849f85070c4cac44d70f57b58efacb62ddf7e462` |
| 183 | posted | Base Sepolia | `0x1b9b203dfe0af6b34f3eb5fdd6e561f286f169544dbf45d6d4f754232502ff44` |
| 183 | evaluated | Lasna | `0x9c48ec2ea28b32cd1bb7b0981dee82981baec31d7f53967ddded7577002f1e69` |
| 183 | noTrade | Lasna | `0x9c48ec2ea28b32cd1bb7b0981dee82981baec31d7f53967ddded7577002f1e69` |
| 184 | opened | Lasna | `0x7bf0a3a328fb4b9fb787ea987c0228f22df63c3e1829735660d0b67e9226dbd2` |
| 184 | requested | Base Sepolia | `0x9b7b952611598085e6be81bc8b3ebf94789757e8246757bda152e06678cb8838` |
| 184 | posted | Base Sepolia | `0xb823e35f2c1fcd3e068c3dfc33846b206700d2c7373fee67d190f69ab68158a0` |
| 184 | evaluated | Lasna | `0x596781d911b6638b42618e97ac73c19cdff97bfdcb9209252e7445a2e7850cc6` |
| 184 | noTrade | Lasna | `0x596781d911b6638b42618e97ac73c19cdff97bfdcb9209252e7445a2e7850cc6` |
| 185 | opened | Lasna | `0x4efc93932789361e0ece506717bcf2788cb9db616e0b184e6bbf789f854a0efc` |
| 185 | requested | Base Sepolia | `0xc577732e42a49cd0bb32327f6d6f1554399a603f3cc20ff24cdc29672ba6e988` |
| 185 | posted | Base Sepolia | `0x48bb1c0015829273b82d64b8a55556add256817870cc4b903ec925f658d9d638` |
| 185 | evaluated | Lasna | `0x47d6b6a3b64a900ae9ac792d824bd3480f8abbcd2fb20641b9c1f260b90359bc` |
| 185 | noTrade | Lasna | `0x47d6b6a3b64a900ae9ac792d824bd3480f8abbcd2fb20641b9c1f260b90359bc` |
| 186 | opened | Lasna | `0x7b6dc520b6c31d8ca26ae2f7aca74c39367b3ab3cdb28031ba2cd91aed5b6f81` |
| 186 | requested | Base Sepolia | `0x96d9912a8e8dec25b30992cf4e6d70e669c73195bbd2f4e61e40bfc8aaa66561` |
| 187 | opened | Lasna | `0x524e0edfdee3e414011df332b9e4f61c5e268398207ebf744e9806c6190e8460` |
| 187 | requested | Base Sepolia | `0xae82309d675d11ffa8832f41e03eef386a514386d351a6d2acb20b13c61d46cb` |
| 188 | opened | Lasna | `0x342d563b8b0a7209cc794f12ed93b9f592f35cbfd86b9f14054515a5a1ec70c8` |
| 188 | requested | Base Sepolia | `0x796dc60287f8eb8a1564b2b1d682348b261ec7b3dff78dade4a016492003f880` |
| 189 | opened | Lasna | `0x6f9a339bc68a3923fd94ea041a05de10cb2b71ca7e4330fc8d486d65b5d69b2a` |
| 189 | requested | Base Sepolia | `0xcb607153d03884a5ac54090d2c894712a2c9c25397522aaacfe50bb801f9e1e6` |
| 190 | opened | Lasna | `0x486e1ab7ae86d2c7a5baa6bc1b1e216fdd57977a5e267bbd54de68e7a1932649` |
| 190 | requested | Base Sepolia | `0x49e9368cc5b8cc0f2c7084f52acd8cd3b6ce9348aad14b65496633ca90af60e9` |
| 191 | opened | Lasna | `0xd031a1cd924e0a683782b04a008f816af752a011ba922ae0c3d29fb6edacc6b6` |
| 191 | requested | Base Sepolia | `0x7c5e40c4e130af3681dd94ebeb6cad82dc52c3dd6fe63a1bcdebd3b690e826fb` |
| 191 | posted | Base Sepolia | `0xf28f3156f63f75fe82c575e4235dfdc1e465657fe102c80f00cb8d8436804072` |
| 191 | evaluated | Lasna | `0x7387f75b64c0f06b911d57ede15bca5dd92f0c61d8c82a8272d2a6d5bfdafd79` |
| 191 | noTrade | Lasna | `0x7387f75b64c0f06b911d57ede15bca5dd92f0c61d8c82a8272d2a6d5bfdafd79` |
| 192 | opened | Lasna | `0xffc9232d1c4f7c3794889b6c1cc3bdc7b77b09788b882ed8facab2ce1e69525f` |
| 192 | requested | Base Sepolia | `0x1b5fba63939651538eeaf07445f094f04ab1ef56097a292b6c2611e9b75f15b8` |
| 192 | posted | Base Sepolia | `0x39d1779130a58ffb10b721898aee66f744e72a28f2b31fca3d6793867ecb0018` |
| 192 | evaluated | Lasna | `0x780d6cefaae67c04321631ae7a0d2f9c6c7fa68af15eeb2d3ac4436ba7a1f7a3` |
| 192 | noTrade | Lasna | `0x780d6cefaae67c04321631ae7a0d2f9c6c7fa68af15eeb2d3ac4436ba7a1f7a3` |
| 193 | opened | Lasna | `0xb8bda275ae557c1e4a4d459647141d8e15850904cf5e203676cc60f398edb411` |
| 193 | requested | Base Sepolia | `0x80d6c29993ff2ea295929a8b7bd452f3d867d6edacf6751941ff25f07f0e9e23` |
| 193 | posted | Base Sepolia | `0x09978fbe4a4a1751279e11c33690d5ef369a2e6ce0709735de5cab38360b6358` |
| 193 | evaluated | Lasna | `0xb848561a0784a42a4af099f4909f3a212e44303562ce6ba93fff5b0f382f9fe1` |
| 193 | noTrade | Lasna | `0xb848561a0784a42a4af099f4909f3a212e44303562ce6ba93fff5b0f382f9fe1` |
| 194 | opened | Lasna | `0x4be437656ae2c3b8ab79e23050788cbe9579aa42d8ae26648aac59b16d8d440e` |
| 194 | requested | Base Sepolia | `0x7f42db6528839777653f8ea803304236f55c89fca286e81c35d332442d664c24` |
| 194 | posted | Base Sepolia | `0x9527e6005b410b26ace9cdb25a8a94db43c8e563a042a22862f6ff252b43ec38` |
| 194 | evaluated | Lasna | `0xffbe9a3eb0116d5560db634755cbf9aadbcfeb25f7ed91b0c772545357e32268` |
| 194 | noTrade | Lasna | `0xffbe9a3eb0116d5560db634755cbf9aadbcfeb25f7ed91b0c772545357e32268` |
| 195 | opened | Lasna | `0x94e40c46937b2235b6903abe006026a4807025f595c9031a13510a2335d2c2c0` |
| 195 | requested | Base Sepolia | `0x49b5ae7db3e906040603a6dc579eeef07adc0a289c0ec9bdae50953ec226e4d1` |
| 195 | posted | Base Sepolia | `0x681ee79f835457513b504f5aec8745c8301595f441e4c427777aad46aec6c84c` |
| 195 | evaluated | Lasna | `0x4e8b2062927a0834f3ebd91a635b51296beec0803dcc302c82a0632480fa9b43` |
| 195 | noTrade | Lasna | `0x4e8b2062927a0834f3ebd91a635b51296beec0803dcc302c82a0632480fa9b43` |
| 196 | opened | Lasna | `0x5589e9b67f8b5de85e609c27c16eabd062bb4bbd011b1c70ed03f7391d013388` |
| 196 | requested | Base Sepolia | `0x8c2d1ca8caa2d0a1c4f4005aaf56d4a184253d0dab87ed1dd64171408ed0c4d9` |
| 197 | opened | Lasna | `0xb03eaa02871f6273b36d815381ac7a24f587ce7fca0e3627274ab1cffcf61f0b` |
| 197 | requested | Base Sepolia | `0xafa49150d0531658035edd4786ee1d91902accf5c6163668b33bc910e480d4bd` |
| 198 | opened | Lasna | `0xb1c84dece8cf037f69b9d80d4e5db8090c8a1520b573630d39abd29d6a82fe6e` |
| 198 | requested | Base Sepolia | `0x87515c701ca3506d871b082303ca4b605e23c54320bb564af9f17c9c5a5dcca4` |
| 199 | opened | Lasna | `0xc7940cf2ab61e848b24937edfb8af6e06f6ef77dd407ecc20fa6027683f64888` |
| 199 | requested | Base Sepolia | `0xee68fa545f7ee76379abc3b02e1a5a68eab74810c58808749c78a11c027f4270` |
| 200 | opened | Lasna | `0xdcb7f6332c62bb3161643cdab2bec99a55d150816e1f897734ff97adef2e13d9` |
| 200 | requested | Base Sepolia | `0xa9f74f3fa05cb834ccf7a5faceb8c9d2a7d68f809ef98185f9f510f674f774d6` |
| 201 | opened | Lasna | `0xf1c2c502f7fb6de7b2ac169a079d3d11fde4c2e3f4d8c945b740338d7410df96` |
| 201 | requested | Base Sepolia | `0x2b82962702efd17b8bf864be307cb7f5ff3596d00f581a26dcd2c9836d46b3d0` |
| 202 | opened | Lasna | `0x1d3af2538fe99fa532fc39aad2446e2be333fbe065176ac38f93ecca530d6b6d` |
| 202 | requested | Base Sepolia | `0x2d34af3c2d0dfee55a056bf66094c0a8e440c12bf428251249771095d4420405` |
| 203 | opened | Lasna | `0x9515965eb9abab5018abd7b815fdfdcbcfaf90c9d8cdd666ae14200c154e625d` |
| 203 | requested | Base Sepolia | `0x6b982a14f49c99c87f1231c5b476b497cfcd4430c09a1fb3738f5c487385e1b7` |
| 204 | opened | Lasna | `0x05b2c3e840f1ef51722dbdc7bf0c1b99b8e21e4531996f8bc941eeda0d17eeb3` |
| 204 | requested | Base Sepolia | `0xb8446096d97192ef75fc23bdb5a4634e65b96f639a1658f783846294a59fd317` |
| 205 | opened | Lasna | `0x5b6c2ed435871b9e7107ec039d5698d9b087eadfcf646ee0d72f1b895aba8352` |
| 205 | requested | Base Sepolia | `0x25480eda898e87f5983e95ced5e6862c79bd504fd8c6c6fb01316e8831401f0f` |
| 206 | opened | Lasna | `0xf486440af78df4a25f8947de9860594424a0acef51275648eabbfe1ebb2d32df` |
| 206 | requested | Base Sepolia | `0x8fa8e9c3c322a0e4be69f52421ccaf9675e21a29a527bac18f5ea9b6236de2fd` |
| 207 | opened | Lasna | `0x19ed1b6e24cd72fe67b4cb05c1b7d2b8d5a0e527a9d60ff8fe1c095ce10bf7e0` |
| 207 | requested | Base Sepolia | `0x39584cb3c403015ae56d665e09558d8df02ce93af58480eab09d08400ca7f9a6` |
| 207 | posted | Base Sepolia | `0x446c908a72369b497f3f3e39a76ff05f5856732ebba205087f691fdafdec02b0` |
| 207 | evaluated | Lasna | `0x10a43f0fba9f0efeab5b98595caf8ef4a0020798401a4c81421e87e7b9a52b57` |
| 207 | noTrade | Lasna | `0x10a43f0fba9f0efeab5b98595caf8ef4a0020798401a4c81421e87e7b9a52b57` |
| 208 | opened | Lasna | `0x244914c207ee294919192dc6aae1f9fc27c532adfa68987a15251bd0e719d71e` |
| 208 | requested | Base Sepolia | `0x25503e01875d93a0a6f35ac5828fe703df13097231d0722cbf683dcd6e491d77` |
| 209 | opened | Lasna | `0xf68c7fa28ec46b91a98bc90d4e936481a7956ebe5df543cd3bcb1aa665982c95` |
| 209 | requested | Base Sepolia | `0x2765f7ef585459c5424bfb9cd34aebe834ceabdae7d861631ac8e38ffa3d1f21` |
| 210 | opened | Lasna | `0x0d210c3f40eb6ae5da0f559f4ef058fbd0c37710f3dadc13df628ae8768913a3` |
| 210 | requested | Base Sepolia | `0xf1e6ff9ca4ee7b77ba54798b0894de3ef6bebf9282b5d1196fd4210f4c230176` |
| 211 | opened | Lasna | `0x68c09984d369ab32180b9264aead8ce4f9cec40bc24e92a1d930fc0a89b6ace6` |
| 211 | requested | Base Sepolia | `0x1730d2f5544d8778f600d7b4f8c201ae4184b0e2d1c0870beae5340d16995415` |
| 212 | opened | Lasna | `0x7511ec8ac20eec4e32adafea5e996752bba564373b73e2b0e81df429ee1c0798` |
| 212 | requested | Base Sepolia | `0x952473cabf41eb8ca14716916620eb05d7ea87d03767ef32cfd5a08958aba4ac` |
| 213 | opened | Lasna | `0xa995114ec3d96d9977ce615402899d7ac332b72238b171f61c25f57a36f54f9a` |
| 213 | requested | Base Sepolia | `0x0bc9e569f6d479d572c6659fe9969c9ab1e8155c955e94a08438017eaacd9791` |
| 214 | opened | Lasna | `0x00a82956f0fe691a3778a9001edf13f8836c683c41dbf41aad7024742a17e550` |
| 214 | requested | Base Sepolia | `0x5d2145d011067046ede55460b54a52fbc6ed18db182155def0562d30db8747c3` |
| 215 | opened | Lasna | `0x4007ce475b01b63a6ba7d841adebbf111b51f2966ef10c1c2d475211eba5033a` |
| 215 | requested | Base Sepolia | `0xf5b634d63e9a9c47150e96189a69da7fbd62cc7580836985557dbb788bc15561` |
| 216 | opened | Lasna | `0x89248457cf9bf41535720369e5098050a3831ba02ee8a1e3e762a51379f4dd3b` |
| 216 | requested | Base Sepolia | `0xbec25aaf241d983a9a5cc7fdf232dd66d44bef0489aa62a63bd71dc174d33940` |
| 217 | opened | Lasna | `0x64e3e7e88aa09701206df54499f8408637fc00d31a27dddc895049020cf129b8` |
| 217 | requested | Base Sepolia | `0xcf40cf0db40a850b2511c6ddf3bf02108c0e44edb79e492eb3de13fd882b11bd` |
| 218 | opened | Lasna | `0xa4278719e251991205c835976f091e3bc3707aca700db3eb92e0f2bcf803b5f8` |
| 218 | requested | Base Sepolia | `0x21d007597ae61bee4027662cf259e36118442814b98f23ca7f1929e4b7911404` |
| 219 | opened | Lasna | `0x1cad744b321edda55eedb056f61a6572a02f0cbf7efe9d8c7b3016a7dcdcf55a` |
| 219 | requested | Base Sepolia | `0xa7de44ab78aaadcdb20b4c2a69d2a684bdc3472b8dd3ba39419a1d5cb255e5c2` |
| 220 | opened | Lasna | `0xecc2496e4d312e1265423322b74219db009065a25e102a9fdd27be41423ac248` |
| 220 | requested | Base Sepolia | `0x707eadccd078f4b3695af8420927d4708e275f49985ad0e4374269f9dfaf8908` |
| 221 | opened | Lasna | `0xdd9ccbfb407eca57f353c18e938860e217a7d94de5d6caa65fd5797bd90f84f7` |
| 221 | requested | Base Sepolia | `0xa730cdd29c4dc3d7596cb24ab1aae0e771c66a4db58dd55cfe896c38fe38ecb4` |
| 222 | opened | Lasna | `0xe0dc96d315afe140e54f6eef5c7869a0cd7397ce9b429509873f2d93aa087581` |
| 222 | requested | Base Sepolia | `0xbb90f0546efc1874857aeebcf42a93389df85d1a917a4de621e0696156f202a3` |
| 223 | opened | Lasna | `0x8f4e5d35e9ad917126a706ebf37a94b88c66987bc51c2f970c54047ef0aab169` |
| 223 | requested | Base Sepolia | `0x3f1c807510a92c99543d1319fe15db8e7b1ccde3416b3f2ee266137f761cf8ed` |
| 224 | opened | Lasna | `0x63c2a06b82ba35235ea0e066e1a0d7b7769e6f6abfb7290db576304f3aa5d4a7` |
| 224 | requested | Base Sepolia | `0x8c3e34c9294fcd1ac782e3b9092da6257dead0d7634a5b73826ade465759221c` |
| 225 | opened | Lasna | `0x9af52a36c5beacc8163d52421b4549fe9cb214502860d93660b6b634bd143cbe` |
| 225 | requested | Base Sepolia | `0x6fd862bb994d00719fdd2d2efda2ff2d68cdbb99acf09165645b9803433457e3` |
| 226 | opened | Lasna | `0x52923345c031e786c1adafe08b31d8fc547f8cafce3829045cd586ad160ffdf4` |
| 226 | requested | Base Sepolia | `0x37aded7fe95661e0f7031b4c100f3de1c0914b6663ef46f044e226a18c0933ea` |
| 227 | opened | Lasna | `0x6623163fc32cd61e65ffc8ab84fca570e903e18cd8cc1f7b8ae30be7da844a2e` |
| 227 | requested | Base Sepolia | `0x157a330702029e7b5720b7d54089e6dc3a179a90eecf3b63f3313e79bd9b4fef` |
| 228 | opened | Lasna | `0xb4e02dc53635648f812220f4ae7c37a43d64dd226b285993126fac7eaef12050` |
| 228 | requested | Base Sepolia | `0x2eaebd1d870198ab94e7d3eb5c05c8c220bfee8f7aaf284b387b526a6624bad1` |
| 229 | opened | Lasna | `0x50eaf73271e6812892b614e836268e21feafeaf949936df1cd682c4feb2340d5` |
| 229 | requested | Base Sepolia | `0x0d1443f9398f32c2b3c0f4cb5683cd69a32476e9a9c997df8e3ef20b74a46a41` |
| 230 | opened | Lasna | `0xc6453fd46d04e2459c137da1520461ebba6ec9748d90b3bddc47eb900d222b27` |
| 230 | requested | Base Sepolia | `0x7506e75aed80ac69d8907363a370563430f485f4e42834c5dcce8d039f0e12a4` |
| 231 | opened | Lasna | `0xaf9faf6296848667412b0e5e34446087c758f4ee12140dd0223e9bf8fb6048ca` |
| 231 | requested | Base Sepolia | `0x57f147a8b451de7ca37a16aecb78c9c0c7c4aef97f1fc06478a05109613d8bb8` |
| 232 | opened | Lasna | `0x77d81690dcca4d8adca7e1451bca3203cb4190c2666a2abbc6fe55ab5f081e0f` |
| 232 | requested | Base Sepolia | `0x3c7cd768f583891f8802e4f78b378479fb22f42f694c6dc060c9e139b63e5a02` |
| 233 | opened | Lasna | `0x54a343996d81ff6a9cc736f7f0a7dfa1be52325fe9bd8fc5f6d1d2dfae599ec5` |
| 233 | requested | Base Sepolia | `0x79e5d02a92ed84969c06da919e9a4f61c3c6b0da8cb19583fa191364b1836f86` |
| 234 | opened | Lasna | `0xf342977a41e2f7d68a31b00a7858f6ff0bf8ccb4ededca45767fa14f45eeee2a` |
| 234 | requested | Base Sepolia | `0xb2a0c9e2d079ed9c09bc8889447bfcb3d0251a3da0366b5369bbc0aca660ec33` |
| 235 | opened | Lasna | `0x9796ca79f926883c3415ff26c3243c41d693690e210f5a5410ef0dba5b43fbfe` |
| 235 | requested | Base Sepolia | `0xe6a0e05391fbffd1b1ffaf958859aba2b5bb90be014fadf8f3b3eaed0ade727a` |
| 236 | opened | Lasna | `0x0625692d89efa2d8553f92bbf1fd540c42c7b91297ac97406ac066fce1814a00` |
| 236 | requested | Base Sepolia | `0x4acf38dbd444b64cef3c1e81c861fb5637b01d09a3950c7cc8ba1696fa3ccf9c` |
| 237 | opened | Lasna | `0xafd88f8dd96d718e3d0350d07dea198dcbba1e3810bbc1e18e85fc67db7dca23` |
| 237 | requested | Base Sepolia | `0x535993ed9894cbc311f6ed346e63ba01ddf81366bef75abea665d3e27cae1f8c` |
| 238 | opened | Lasna | `0x58d96e3226d4777068f0aea9e8f9a33af19a61d9e082e76c2c3a9c2824667229` |
| 238 | requested | Base Sepolia | `0x7c844190c1444a5a8ce666808b62601548aa9e24b83615858c1071e191e5ac77` |
| 239 | opened | Lasna | `0x58d7ab2833fec41bf67cf2382a0868adc43f7962efdfd1488fe5da6cb4d4e5cd` |
| 239 | requested | Base Sepolia | `0x4c92fd9ac4157e897b90f6db3dcf0ac5c03989225bc5260e0871a53e97eff7eb` |
| 240 | opened | Lasna | `0x4d4659c94863bcfeab60580e3c52695141af3b0b14cac558c5b3f2eda1b0aa07` |
| 240 | requested | Base Sepolia | `0x1068ef0034f9827e3c3fb0d30516b9d9ec684473269201665f50b2be64c1b2a6` |
| 241 | opened | Lasna | `0x7bbf7b4381bf2fb06a1aa110b77228a8dae6a08301ef14d3c70839472f0e4702` |
| 241 | requested | Base Sepolia | `0xfc7d44e4fb50356e68af2af5fa5d53b7fdfb8efe303495491d16d7fd2998395f` |
| 242 | opened | Lasna | `0x0aae24385d9631bf6a64dd54682d061630f25f498c90c70bfe2eee8b260f46a7` |
| 242 | requested | Base Sepolia | `0x5256b9253d9c24343da99f67594eef4de0bc77f9e844fa521de4dd5ab5b61be7` |
| 243 | opened | Lasna | `0x61409654c8e95ed408d818484cc16c6b95c91b452ea130be87f9a3f07875146e` |
| 243 | requested | Base Sepolia | `0x4ce28f1353207c95b8b005ddbe48c393e75792c00b18c1a9002342ed77b3f623` |
| 244 | opened | Lasna | `0x59df2b0ad8da43f2753628670180a6c3f1e59bd8fd4f51bbf74b38acd16e3aa3` |
| 244 | requested | Base Sepolia | `0x063d5bce03b43c3883bd920085a2c379ff7ccd0b2c8d67dc7c4676511a8a63da` |
| 245 | opened | Lasna | `0xc0af26aefebbfefa0ec79ef178b63d020b45bacfb97dba1ac0ccf3e121c9d5de` |
| 245 | requested | Base Sepolia | `0x79a313580e96229f5ad72ffb361a7bd1741b88b93cf4adec95d059b803c83fd4` |
| 246 | opened | Lasna | `0xcfb23719b5e93b40f7cf46648422aa3f0deb35368e6b29c4b3d943f0c55196fe` |
| 246 | requested | Base Sepolia | `0x0d9e41ca19cee7bfdf976ce5bd8941e7571b06d2d8c3f6510d51a4b63befef7f` |
| 247 | opened | Lasna | `0xdd35fadf82960fbacf58adf0e1c3f77f09decaf4f5ff0198460767512d6140c9` |
| 247 | requested | Base Sepolia | `0xa03cfb0293b8c6d5c4dad3f903917b2a39e2e24331319c0221dc3cce131f2c07` |
| 248 | opened | Lasna | `0xa29b0b4ae842d2a7b56f54de9643aeafedbd8e70a1f28d8a938058f1d47d581c` |
| 248 | requested | Base Sepolia | `0xc009349d23f0eb91e9606b292df00795a4358e6ecc34ee74376d7edfdc86606d` |
| 248 | posted | Base Sepolia | `0x224af81702773c5f1ffd8b25ebfd06cb029a47d6a2ad86bce4825571178b7bb9` |
| 248 | evaluated | Lasna | `0x1ee735cdc3182f16282ecf84a134d6073adc6f798b3e01ad26c0bceaa5523294` |
| 248 | noTrade | Lasna | `0x1ee735cdc3182f16282ecf84a134d6073adc6f798b3e01ad26c0bceaa5523294` |
| 249 | opened | Lasna | `0x4e4aed4508ee2bc3ee743ca7bfdeb15d9ebcc277a1910f0a90324df534bdcd41` |
| 249 | requested | Base Sepolia | `0x6a8c95a610845f1a59e7f2b25d2dc732f83c7487535cd9439b42cd51ec935f50` |
| 249 | posted | Base Sepolia | `0x78f7bd076f1ffbfa255c14e2c0629d71cfc46b5a181e2a3b1f6d79dd1599f0b2` |
| 249 | evaluated | Lasna | `0x55d30601fe426eb4fc0734e2b5dca410035e40feb28dd18c10a5fda8cb377995` |
| 249 | noTrade | Lasna | `0x55d30601fe426eb4fc0734e2b5dca410035e40feb28dd18c10a5fda8cb377995` |
| 250 | opened | Lasna | `0xf4c1124c73e81151ff68286758f27e0c782e1f3ccdcdd4094d0f96bd3318b40f` |
| 250 | requested | Base Sepolia | `0x91b9889171c69b552d93a9cd0ae68c3c95ea3ec11189a7c0cb4d7dcbb776061c` |
| 250 | posted | Base Sepolia | `0x6cb59a72987e46b664765a1930baac768935bb6bc5a3230d0becc299ebc8ebd8` |
| 250 | evaluated | Lasna | `0xbb6a0d8a8c8da9e659b27b837bf601d45935d49cba23edae2ade5916ca137e3e` |
| 250 | noTrade | Lasna | `0xbb6a0d8a8c8da9e659b27b837bf601d45935d49cba23edae2ade5916ca137e3e` |
| 251 | opened | Lasna | `0x6a409929b8923b624f777a39040daa0d66d183a1aa71e43d9ff934040bdc50a5` |
| 251 | requested | Base Sepolia | `0xbd10b8076da205154049fea108c6afe382ca2937e45b28371321f88ea4c02e6b` |
| 251 | posted | Base Sepolia | `0x1d39b1ba96bf2e7330d0c38a500608ed0dc34485500f8c956845db6b4010c0b8` |
| 251 | evaluated | Lasna | `0x9a397e9c3c486e445e804d14875f9b166236d75c008dd0a68a2a6e59dbdb88d9` |
| 251 | noTrade | Lasna | `0x9a397e9c3c486e445e804d14875f9b166236d75c008dd0a68a2a6e59dbdb88d9` |
| 252 | opened | Lasna | `0x01e4a65b8b92c5db1132ec139865698ad649cd647d23cbbc649e71fbb26c4b2b` |
| 252 | requested | Base Sepolia | `0x5e2abeb3cb02fdcf8b51b84fe6ca749429311bc434bafbbeb4d28bb5c6d4b683` |
| 252 | posted | Base Sepolia | `0x37eb71a4fe55b1379c4f87ead143f8d484ccee7aa590f4a0061bf15818b586d4` |
| 252 | evaluated | Lasna | `0xe27ecdc56b7e440e6b34414a4d52abe8d02d64e04e4a1fd80f05f5d4f1583db2` |
| 252 | noTrade | Lasna | `0xe27ecdc56b7e440e6b34414a4d52abe8d02d64e04e4a1fd80f05f5d4f1583db2` |
| 253 | opened | Lasna | `0xda0b1d4f359459315c6dcad9a6746ea54279914878be814a6b26e9eac3d5d128` |
| 253 | requested | Base Sepolia | `0xe1c87b5242f542df1d6a5a14308fc00b24c29789ebfbc403efb388d62103dbbd` |
| 253 | posted | Base Sepolia | `0x2d4e6cec46ca2fd35b47d8bdf05ee369b3949a692ef818ad89ba022632443612` |
| 253 | evaluated | Lasna | `0xd6c996ec0752140c3070d63c6212270e01493d1fb4a4df8de22253de89f6801d` |
| 253 | noTrade | Lasna | `0xd6c996ec0752140c3070d63c6212270e01493d1fb4a4df8de22253de89f6801d` |
| 254 | opened | Lasna | `0xd6a87645251c3cca8656c79d050e0860d7b4bc49694ee04435b4af27ac66bb07` |
| 254 | requested | Base Sepolia | `0xc71fa9ec5c3cf2da6080a6549a46a2fc7b458c07b575a63201b7738b8b6164ad` |
| 254 | posted | Base Sepolia | `0x4aea757111e901e44b8fab186a599462f124c928856c075b0fe10ac87edd3895` |
| 254 | evaluated | Lasna | `0x614c931ca152512dd21b110288f07e92afe90ad00b58977094bd91c38a870c16` |
| 254 | noTrade | Lasna | `0x614c931ca152512dd21b110288f07e92afe90ad00b58977094bd91c38a870c16` |
| 255 | opened | Lasna | `0x921c412b1dba88834c446e65672c3b1d8f12cbb245e3add4d2c269f06a930287` |
| 255 | requested | Base Sepolia | `0xbc746ff51091eb5aff76682242b2d881e898328c60c85632e4e613d98ed9efaa` |
| 255 | posted | Base Sepolia | `0xc517c8d1beaca9c7d67de1c7940453d30b0d32c7024b91116ecf487a0e4098b3` |
| 255 | evaluated | Lasna | `0xb0fc219ef3101cbe3a3120422f59f5570512b2013de89c0cdbd292c7bf96aace` |
| 255 | noTrade | Lasna | `0xb0fc219ef3101cbe3a3120422f59f5570512b2013de89c0cdbd292c7bf96aace` |
| 256 | opened | Lasna | `0x89e987ee4a334f31a760f3bddd2421bc2d3449e8a64540f87e98700867dcc513` |
| 256 | requested | Base Sepolia | `0xcf79650ed817056228297b300d68a3c940a2653dfdcf64d6bb500c50655eca44` |
| 256 | posted | Base Sepolia | `0xb71e0be35547f9a1a2a08992c03a2ae71b442e66ff45ef3b73d825cd2eba9cb0` |
| 256 | evaluated | Lasna | `0x795920eb51930d523855d46a32f0875154eb72e48596a74acba4dc86f63ba9dd` |
| 256 | noTrade | Lasna | `0x795920eb51930d523855d46a32f0875154eb72e48596a74acba4dc86f63ba9dd` |
| 257 | opened | Lasna | `0xa5e76afe7d2f76eaf6ad923796cd929566d3d3e4058933225a1f94b89b02b686` |
| 257 | requested | Base Sepolia | `0x0b3b1d06ef46ca8a3f02a4be7b8dbe94423b7b13ee55e5051baddf2e655cdefd` |
| 257 | posted | Base Sepolia | `0x14c5697644224d74e092eae4bc30a0e5a98ff851bf5a56037421f551938f9693` |
| 257 | evaluated | Lasna | `0x24db524a942f70bb5dd7c03cecdce38f81f8ebe8ff12acc32f300c37fb1fabcb` |
| 257 | noTrade | Lasna | `0x24db524a942f70bb5dd7c03cecdce38f81f8ebe8ff12acc32f300c37fb1fabcb` |
| 258 | opened | Lasna | `0x3325dacc7280b3a172c836cf5c0afb5b7094e4c9db678783e936d6006585b965` |
| 258 | requested | Base Sepolia | `0x131558de394b28dd5d45c3a73092240872b0830ae65c2dd0eb2a0094a1329a56` |
| 259 | opened | Lasna | `0x8c45415e9393db82ec28736928b37f42a872a6ba3ebc239aa9c0867f369d3a9b` |
| 259 | requested | Base Sepolia | `0x818f93b160e9fa9a5a1d6572ce74abdc2afcc72c8b8885369cca24e657274fc4` |
| 260 | opened | Lasna | `0x82ea35e986a3fd09b76107884e0fa84df71d1b0b04414237244f8fe9f9f859b0` |
| 260 | requested | Base Sepolia | `0x2a6b843195e240724d89e999a9b48146340307b0e32a20739d8311b1bf7c30ce` |
| 261 | opened | Lasna | `0x7017e44c6bfeac3227f1a8a6c96ae7acb1255a14f4246f8ed14f4918cfb77d1f` |
| 261 | requested | Base Sepolia | `0x43ff3235a6460084f4e1ff9e71fc4e6051d01cbd9d8bfb73ede36221e0c65ab1` |
| 262 | opened | Lasna | `0xc66875a28a205734b72d8723100cc86825103fba53effab2ffa64267f4d8e231` |
| 262 | requested | Base Sepolia | `0x05e43d3446d7b601fe6306619d64939c80ff9d8f4d02ac8b2e13537c77924f2e` |
| 263 | opened | Lasna | `0x85e7935d13c0bcf0355d2f548a42cc8e57422e2aae210a85f007608a16d3a769` |
| 263 | requested | Base Sepolia | `0xeb2bfa84aa28616312e2d6f14e71145620aee0163b38130620d0515ce7c3c63c` |
| 264 | opened | Lasna | `0x1d428895e4e016ebc40754dbbc6d5dc0a7c257b81248dc5bc5ba0c98a0dee098` |
| 264 | requested | Base Sepolia | `0x32f9813ae8fa8f677dfae6a3b6d6ba50cf23954ac64aa3a822d8b0cc32312427` |
| 265 | opened | Lasna | `0xefcb3dfc43f2b6d8f2fcad7d4d09778bd8da0194d1cbf31f857786e82fac3c12` |
| 265 | requested | Base Sepolia | `0x3c11040229459ea4b69ed4d0479737a52d38ac479553210cc3db94ba097bc1b2` |
| 266 | opened | Lasna | `0x0e4b27af5392cc65ffd71e8bfc5efe71fca48e602931c2db1c42be940822b307` |
| 266 | requested | Base Sepolia | `0x1edec6a842703e2e64a6a1fcb033754edd0a2a786c365eea3f561f173f192cfb` |
| 267 | opened | Lasna | `0xf5e753647140277011e80b9b06a5b1934d5f48e0ef756467f2731b355e84b338` |
| 267 | requested | Base Sepolia | `0xbc06951e4b7d2b7cfe2571beef267fafd8115572abc6d8453978142e9bb8f785` |
| 268 | opened | Lasna | `0x3ec83b180bc635339d1e7dfe9497addfab93327c0159c76ce4fae282bb230fee` |
| 268 | requested | Base Sepolia | `0xe0e8c3545800166e1d9c475df3c19ad6b88a26d43af585e704bd57af764436af` |
| 269 | opened | Lasna | `0xcf1381dda654e5c555fc69471841c8368cf90b85fae0e12e4876a4048ed37212` |
| 269 | requested | Base Sepolia | `0x2e33299987967b1db73aeb2d56ba3689b216ef1b69cac38c2b10eda3603ba94e` |
| 270 | opened | Lasna | `0xec96c34595cb8fe230aad002c891b8c7100b4f1e3e5b9944c6c082bcfd3fe391` |
| 270 | requested | Base Sepolia | `0x0fde67e688d1695c56bf82c7a853198b3ced41252719346a304684b7da4d778b` |
| 271 | opened | Lasna | `0x7fd6c5dee04ac40f8d1440794b0eeb7cf32563b7967f9439ea8f9199ae999840` |
| 271 | requested | Base Sepolia | `0xfed62d98b5fede34c037a4314b062597537ce933c5fa0af4c304d52c184125c6` |
| 272 | opened | Lasna | `0x61b556009cb13e709e6e08418b98c0a04054a19eeaa22a8e09e7ee2a120ad9bd` |
| 272 | requested | Base Sepolia | `0xb6eb38bb360e9de6094510eb312aba045ce166ac7546e5868d64273f91338c47` |
| 273 | opened | Lasna | `0xbd2423512ef72aad97f450a89bcb8f8add0ab1ca833cd2f476cd39ee7c1a8c4a` |
| 273 | requested | Base Sepolia | `0x9108eaf717fcebbd160e0b1a6d3f043a1e0696e285e4449181a5d6e6e3adc9a9` |
| 274 | opened | Lasna | `0xb751435193f14deefc5ab394d5f174b661a0368fb4f9db7c4b5dae5e6c107e03` |
| 274 | requested | Base Sepolia | `0x86689c491f9ff1b986d41f082196320c26ac84dda090a4593167f59cf45563d6` |
| 275 | opened | Lasna | `0x3859c048c16e41b845e2382fb6a01397f014edf56d2e518637dafeeadb94a6c8` |
| 275 | requested | Base Sepolia | `0x15f4689613ed75f773c56cd8865f2ed8f7ccbdd8006ab72a145a37162f3533ea` |
| 276 | opened | Lasna | `0x204a058357e4c775f9e5fb78dcc8a20eac35f55079e4a8d5129531753bd91f54` |
| 276 | requested | Base Sepolia | `0x0640b5185a5c26ffd6849424abe78ed2176a1aa6eceb2a79e71412501f21ca69` |
| 277 | opened | Lasna | `0xf9a113aea9a285d376143f0e5f0fd0858c81f4c8dcd64b3ad51029d23a800928` |
| 277 | requested | Base Sepolia | `0xf3a805073b4149ef7dc8d33f42399f123ca38eb760c541927bbbf8ab32424417` |
| 278 | opened | Lasna | `0x4c58348f41b2aa3c21074df418bf056437a2f6d3f4397a74d74b0817816f32a9` |
| 278 | requested | Base Sepolia | `0xda3223afa326bf28d2917c33d96afb01cd6644882a1a3bf1502f7a376b307c4b` |
| 279 | opened | Lasna | `0xf02aaee4729b9e479a8c77586452f6d2b2716311f80e708254ac014fdd76e298` |
| 279 | requested | Base Sepolia | `0x5bbe0b85d3918c27af75aaa63cbee95bb943c366ba9ae06e326a484b1fceb2c8` |
| 280 | opened | Lasna | `0xb09a9807fb4d4ddfee1bccbe342080ead294e7028b05b45955138d0bb46c2b54` |
| 280 | requested | Base Sepolia | `0x464ac0f994a5b68405f066a5fae5afd6114a7c5ae13dcb00d1e6fea31055bbac` |
| 281 | opened | Lasna | `0xec8def826d4bd9d66cb80ac5cdc36f5dbda73fa179fbdbb9d9c8c78c01fee575` |
| 281 | requested | Base Sepolia | `0x8dc079d5437caf8bd46ab8bfe52a960c9fe52fa0b6d9dffc4f276194626a6fb8` |
| 282 | opened | Lasna | `0x05a5336cc9d94b25a9daedd026fc30da4593a1d4082e66c3d47ca1918a7622f6` |
| 282 | requested | Base Sepolia | `0xf4e2e59465fe7a0ff6058624336d6c7d07326e1dfa1d567e6683617ab31816bb` |
| 283 | opened | Lasna | `0x6a9eab994083fdcdd7cbcf6fb26f953b5e69b429c52dbce5a3b8357ee0dd2d46` |
| 283 | requested | Base Sepolia | `0xff207395d5081d52ac0912fefdc0300ea8508d7a3a86027c0622877f6f2f7fcc` |
| 284 | opened | Lasna | `0x49847030f3c798672d9f18ce6a7bac12202fd1dcdea58a1db6600304c11cc69d` |
| 284 | requested | Base Sepolia | `0xe1464150b5e0f8d453c2d621ea1abf08d532e29d2f4a62d696f3220ab3a29160` |
| 285 | opened | Lasna | `0xce61ee29a29bfe0e06a321732a845ff1ddbea7064e91d79ed06af1ce1023fd2e` |
| 285 | requested | Base Sepolia | `0xd97fc441f5bc2a011bb38cddc141f4df9b2367f9908daee6179e92904e188910` |
| 286 | opened | Lasna | `0x8365344c86633d39ac1b14068a7c4ca9ea7df49f01f4ad9aa1e23edf331f9586` |
| 286 | requested | Base Sepolia | `0x5ac9de96c12d695afea32112e5e9491fae7885452a869bbe10b4d39e90addf5b` |
| 287 | opened | Lasna | `0xb9e64178e1195493ced3bd7562f667153cb88c6b89c27f09d7cc75748474b0d7` |
| 287 | requested | Base Sepolia | `0xcf894b9f24a7dae18a4c920ba46679197a19987e731361fe36ae4955370ee072` |
| 288 | opened | Lasna | `0x12f8b1a0c2e7a024bafa01aa09f75c7e9bebd6cd14ecff2700fec6f4924a32b9` |
| 288 | requested | Base Sepolia | `0x25d142f35ac234c03d7c08fcd2aacd113925beb56d390a0f540479fffe550b2b` |
| 289 | opened | Lasna | `0x7928ea7be3c384713fc093d24a7bfbf61464694eadef26340aa19387d4d7d799` |
| 289 | requested | Base Sepolia | `0x641580c90f6247bbe2bf68605d31485bd8cd13a24df79837b1edfacf69c011ea` |
| 290 | opened | Lasna | `0x246d0a514329258792f649d6cf8cd5a060f97a7b779ed1fe6a99f15706ea0573` |
| 290 | requested | Base Sepolia | `0x407fb84ca12d9ba2aff73052d03c79b407c7c69fa371be0c8b21523acfcc1791` |
| 291 | opened | Lasna | `0x0b8c3fab2ec4fdf1a4e325385415ef26be6155e03aee7e24aab77af209d979e1` |
| 291 | requested | Base Sepolia | `0xca2e9eb22ce90891a741eb573debfb2e5e9b9f55256d352cc6fbba46803dae29` |
| 292 | opened | Lasna | `0x2b35aa70cdceb6aa36226101162bbb6736bc09ac2e3576ec9f48d32094bdd214` |
| 292 | requested | Base Sepolia | `0xb3cfb06533efdbcda21badc8b80e7204815c582cedd5a61aeef3a1f3845f69a3` |
| 293 | opened | Lasna | `0x6399d992274ebeb23840588a46231e0e58d016e1356c6f113384a8c84c790eda` |
| 293 | requested | Base Sepolia | `0x2f748ca216cf3ec21bfae07811122405c0c0228e631b6a49ea41407000ea4026` |
| 293 | posted | Base Sepolia | `0xde8c8146d922fbfdf5ea6c3e0c315adbbc1a1f37c70db3737711fa00346ee58a` |
| 293 | rejected | Lasna | `0x377d2ee43d6db803c816053f9388b285d34ee0abc2c1853c46f2ffae257298dc` |
| 294 | opened | Lasna | `0xcae30026b168c99af4f1e1e451dcc256f961f77efd0bbda221ed819ba9004869` |
| 294 | requested | Base Sepolia | `0x2a0515642f327b6b091028f2e3ee24c85133b7a2e3b7ca88b8178ad3a4662270` |
| 295 | opened | Lasna | `0xdddad43ff83bb562742527bdabb57c41b4194ce65da95a9facde74d406366a7b` |
| 295 | requested | Base Sepolia | `0x96523cfe3517f3bca8908a609e58098aa4bfed3779b28139bf7e49f40172d56d` |
| 296 | opened | Lasna | `0x03597b4fe85470dd8cbe703306ec5532bdca6d18d17eeed39317facd42472669` |
| 296 | requested | Base Sepolia | `0x1d98bb12f4da914d7e9fa3b5ee2b5a7a2199686a7a328178e84b3267bfed7636` |
| 297 | opened | Lasna | `0xdad83262326024f91323aa096fa0624e7ec7151ea29f782de10a4787a05198c8` |
| 297 | requested | Base Sepolia | `0xeae75b68a50ea88d6bf966a2a7e1efd8e1ba5c2663885d7b066a8e3fff34abd9` |
| 298 | opened | Lasna | `0x64a0c7cad4219893097ffe492325ad273a15aa4969899464a21d34573259a8e2` |
| 298 | requested | Base Sepolia | `0x53067fb4ea437c34b00a7b759b0b9c1c609be5d3ad8d9a881b9c4e5b6bdd87af` |
| 299 | opened | Lasna | `0x0e1e9b77d59dc153841a24912554cc79d25cd1d4a0c0e8ee3335590c288227f3` |
| 299 | requested | Base Sepolia | `0x5dc4ea0df5c59ab4631adb8d156b8322be775c944da899b4fff419beb62217e2` |
| 300 | opened | Lasna | `0x3bb17397a6485453f48af8785c37235717468d6b983058d1c43288e7c91fa4e2` |
| 300 | requested | Base Sepolia | `0xd04955917d515f9995b7c6c8c6ef77375441dcf9dbb0b79345a628b2f21f08e0` |
| 301 | opened | Lasna | `0xb9865c41d972c88dc94aa5597321c0298a13bd30878ea6138e16e163cee32e47` |
| 301 | requested | Base Sepolia | `0x33ba422c71de09d16bdb82e7390d42f0bcdf27fc51f128383083a16c7c22b4e2` |
| 302 | opened | Lasna | `0x8edd045fc1e35d842a99d31990e0e234694f2b836cb4cb204f417528bd94120a` |
| 302 | requested | Base Sepolia | `0xc9af97da093b97b965e53cb6c14b2f8dc5d6ee3875bd730129371034bda86b7b` |
| 303 | opened | Lasna | `0xe8b4fc28b06984da483458eb8714840cda09e41a1e9d381941cf3b0fb8b677dd` |
| 303 | requested | Base Sepolia | `0x508fbf0b03620129574b0687391ef84811a6170f39381502dfa51b87d399e3f6` |
| 303 | posted | Base Sepolia | `0x5ddfed35cc47ed136ebe65f11234e357f65ae7899f6abe7bd8a1fbb4a30de524` |
| 303 | evaluated | Lasna | `0xcb36c458bcf48625a2dc867513ea3d1fafd59b41de8d2603dad04ec63548c204` |
| 303 | noTrade | Lasna | `0xcb36c458bcf48625a2dc867513ea3d1fafd59b41de8d2603dad04ec63548c204` |
| 304 | opened | Lasna | `0xcefdd2bec5588fc5f65b21acd603e99ccec2a2617c62736235a0b900cf23d157` |
| 304 | requested | Base Sepolia | `0x889c05be84d97b0a8643745b124ff56142ac5a8ed92784491d22e2bf35fb2501` |
| 305 | opened | Lasna | `0x69959366f9d70968668b5acac000cdc6d287bc7ec223df59bd057ec62ae5707d` |
| 305 | requested | Base Sepolia | `0x1271a6fa272534a718740d97ba14a8ad5dc8dd04a3114d6fb84d81c852c44be2` |
| 305 | posted | Base Sepolia | `0x2311231efe1d342ca6ef26cf8deb9a765897b806114b749a1e53dd116b002c15` |
| 305 | evaluated | Lasna | `0xa7f109e301637f7b63f3f63677f43c2b6d4caca9277a97c11a13908802dba8ee` |
| 305 | noTrade | Lasna | `0xa7f109e301637f7b63f3f63677f43c2b6d4caca9277a97c11a13908802dba8ee` |
| 306 | opened | Lasna | `0x4753290ce4c230729f943b0c32590f1bb4f4d6fe67df5d5fcb129441cfc24892` |
| 306 | requested | Base Sepolia | `0xd4b636bcb829d8c401362e63d6d3eb16e91bdf79ddad0e41878755785a8ac9c1` |
| 306 | posted | Base Sepolia | `0x146eec970397eca8917a4e57bc76bea8fa7839df6bcc5338b34df91704fb9d8d` |
| 306 | evaluated | Lasna | `0x0b25881acf89b7e288cd5973758697ebbb844573ce89c751c773b043c9ff6629` |
| 306 | noTrade | Lasna | `0x0b25881acf89b7e288cd5973758697ebbb844573ce89c751c773b043c9ff6629` |
| 307 | opened | Lasna | `0xf34d252d6906f0a6ccb5b1d8b0e74588e4dc8d8befd768d48f17791bb366994b` |
| 307 | requested | Base Sepolia | `0xc5331775e008b86906e8fedafefa06c5f63438765fdd7e1bd1b946686ba9c2a5` |
| 307 | posted | Base Sepolia | `0x3cdbd9aa8e173a129f896e0ec234eeb657ddacf06cadf0ab126e15a070630111` |
| 307 | evaluated | Lasna | `0x2c5ce4114a8b8978b19ac441ee58b6fdeda9f982d7e379eee6949ad6d8504d31` |
| 307 | noTrade | Lasna | `0x2c5ce4114a8b8978b19ac441ee58b6fdeda9f982d7e379eee6949ad6d8504d31` |
| 308 | opened | Lasna | `0xf6462e6b76e6af51c4ebbb051ed2d8d856547d2cec08a6de999a078fd985ce65` |
| 308 | requested | Base Sepolia | `0xca0de2c5310ed89b1a3eab808e2eaf431d0a56a7ae783c0fbfd29858b1bdf7fa` |
| 308 | posted | Base Sepolia | `0xd5d5e9067e064e7a8d4970187d9806a4f68c5ece94c3d10d7f9ed1e0b323919e` |
| 308 | evaluated | Lasna | `0x3f8bf936951a07976ce56c4ca60d1a44fe8f085c51f3ee73f51d9cc7a4c4f031` |
| 308 | noTrade | Lasna | `0x3f8bf936951a07976ce56c4ca60d1a44fe8f085c51f3ee73f51d9cc7a4c4f031` |
| 309 | opened | Lasna | `0x9cd4fef1089d32a582df380d36ce57533ba4ff1ca907186fc4ed97d4fb639e33` |
| 309 | requested | Base Sepolia | `0x695bdb17e80b6105c3191653165b76a8b0b93f458d28b18eea835804fcb7d54e` |
| 310 | opened | Lasna | `0x7a7ff861d9d16db79a8af6ce8c3e2008906014f81278a2362c06e42734e4850e` |
| 310 | requested | Base Sepolia | `0xd4181bb51a17482300ba9d65cbe89352800caad092be65a4174471bfe1159e40` |
| 311 | opened | Lasna | `0xfe30e276e8e565a9675fbfd7eef5bdd84a44c592dfcc0d0e9bdcd8ce88f4a78c` |
| 311 | requested | Base Sepolia | `0xcd9d5412108f9f0096adba68814195cebb998c3b054accbbe2b92350d70c7efc` |
| 312 | opened | Lasna | `0xec30dedf8a9fc17d9f53e84b29bd23370dd9629c477ce97fcf66b0df881b4a29` |
| 312 | requested | Base Sepolia | `0x885979ed8cd97854b9dddf0cfec4f9a46fd2786f36f3b3cfc0a20f7d5d7be2ba` |
| 313 | opened | Lasna | `0xf3b179ebfac3fabf1966282efd4dcfd870b778add3f42a76e973a1ed06637f26` |
| 313 | requested | Base Sepolia | `0x2a490c2d0424b132788932c4bed4d78a2852a0eb4a38216c857ef5665d17d084` |
| 314 | opened | Lasna | `0x77bb44db42f79444e7646bc7f3208c8e1d5eacfa3444e134dd845dea53a7fb74` |
| 314 | requested | Base Sepolia | `0x6cbd60b373f987f8a1491f7141e7ba1718171c0be1d590747749909e4885655f` |
| 315 | opened | Lasna | `0xf087a1856bda3dd8d67e5ed5c4a0068df982fba9bb8e44d16a82e8ecf6150e09` |
| 315 | requested | Base Sepolia | `0xa4bee0ac18e672df9f2a9728aa8ad3c20fa7c53e3637137e6cec8382468beb51` |
| 316 | opened | Lasna | `0x09ec2fe765be1b451e36cd5adde0b1e7ad65f199fae8753d1352a72c2622609c` |
| 316 | requested | Base Sepolia | `0x4d3d295af8f39fd825679dc34cddc2654caab4df8af6e27c9fc4068a242bb6bc` |
| 317 | opened | Lasna | `0x8ecabd74f46e259e1923eb1aa4a486f859d5caff87715f4d3c94df88ca70f6a2` |
| 317 | requested | Base Sepolia | `0x31da51fff28a0b1ecc1d7590118ff4ceb2167f05927a5c532c51b8d8b0e41982` |
| 317 | posted | Base Sepolia | `0xed406c1d55ed036ef154085f49d41b520f996f2f578a1433c2af6f4a46cd228f` |
| 317 | evaluated | Lasna | `0x5083ae1beafa115593c946aca7c2eb635811d8e9f312f7337efc69b2b15046a6` |
| 317 | noTrade | Lasna | `0x5083ae1beafa115593c946aca7c2eb635811d8e9f312f7337efc69b2b15046a6` |
| 318 | opened | Lasna | `0xb6ab4fa98d9e7b246d2965ae049d743f92ed26e9afc1891be9ed2d7ad048c19f` |
| 318 | requested | Base Sepolia | `0x456529ac498b85317a35fd7141d8a211e1910be887f1bafffa0b3a498697a5a5` |
| 318 | posted | Base Sepolia | `0xb6130d3b5f8bbccba0f3ce69b77175f06bfd45b81bca4490bfc66e7f92a45797` |
| 318 | evaluated | Lasna | `0xf454904fd0bd1cd3d587c4bf07dbe3ea529c5e927174cafef6bf1ca381c2cdd1` |
| 318 | noTrade | Lasna | `0xf454904fd0bd1cd3d587c4bf07dbe3ea529c5e927174cafef6bf1ca381c2cdd1` |
| 319 | opened | Lasna | `0x1fbb6f25236fb1e9a9d67e4eb806c235d57cdedb23857e5d75c6e22b538e071b` |
| 319 | requested | Base Sepolia | `0x748f90a3a9c9e1f94d858769e29dcf1c2ff5331e6866f094a76fc43287dda721` |
| 319 | posted | Base Sepolia | `0x83d6cacfaf03b038cd3a8fc52733f3a1cdad1ecf5de7a7c0c116b6ae23530ff8` |
| 319 | evaluated | Lasna | `0x7bbf0582d74147e69a3afc0b0ad73be90a7f3e6f10ee954b5ae127be0bda9dcc` |
| 319 | noTrade | Lasna | `0x7bbf0582d74147e69a3afc0b0ad73be90a7f3e6f10ee954b5ae127be0bda9dcc` |
| 320 | opened | Lasna | `0xc9995830a3b47fd3800524c0cb1b58ceb6e72d2eaf48651a8aaa07c985e89918` |
| 320 | requested | Base Sepolia | `0xfd75926217c4cf64d841b392cc1e46b9d920631a2c7707d36e300f05d5547b65` |
| 320 | posted | Base Sepolia | `0xe2fe7df0b372f1c3d678407086ef87560bfd773098de7bc49be3259eb78a960c` |
| 320 | evaluated | Lasna | `0xceddc818788d10b66d1828024b64cd2b9ee3bcfd66c294f173f6fad18b46f39f` |
| 320 | noTrade | Lasna | `0xceddc818788d10b66d1828024b64cd2b9ee3bcfd66c294f173f6fad18b46f39f` |
| 321 | opened | Lasna | `0x0cbd7df1c7c488a3af743fbd6a5578aaabe8299ade89264947f62ee667e1daac` |
| 321 | requested | Base Sepolia | `0xa8e9f8dc3e7642cc4f410bd275042e1f66ba4c82574daa121717070c1d77cf38` |
| 321 | posted | Base Sepolia | `0x9775823bac7186a6acaa57d2f532d0f2ac19999261caf95ea356de3b23d5cec0` |
| 321 | evaluated | Lasna | `0x07f154a0f410443915a624c38a7206d5294fea0f8e8508d35c57926988c23de1` |
| 321 | noTrade | Lasna | `0x07f154a0f410443915a624c38a7206d5294fea0f8e8508d35c57926988c23de1` |
| 322 | opened | Lasna | `0x4b39c39ec55b979239cef7767800987b3bff463322c43d6f2c6efd4f5378b9f2` |
| 322 | requested | Base Sepolia | `0x20f8dffc8e0d6a96fa73949c2c1f81ce48513bbdb1ff328b2ecc60a77fca3490` |
| 322 | posted | Base Sepolia | `0xcfdeef8b5f6b4c4d055ac6b0e73d27315fb3afe501e075a701a7315f1290a9bf` |
| 322 | evaluated | Lasna | `0x0996d1dd0e850a20b6d0811f2b3ec0b1ac89d3bae77fd3aae4bf74253cc1c45f` |
| 322 | noTrade | Lasna | `0x0996d1dd0e850a20b6d0811f2b3ec0b1ac89d3bae77fd3aae4bf74253cc1c45f` |
| 323 | opened | Lasna | `0xb98848d894c67ebf869f3092c47bb9cd3fced211d8b97b4b1ab1b930910f900e` |
| 323 | requested | Base Sepolia | `0xf3c1dd8c91a238f7855ccd748f89b5bc23bebd97e02c72db643fa6da69098002` |
| 323 | posted | Base Sepolia | `0x563e456614caf75fafcf7223132c54ef4cc74527b8261d79c1d95cb99c2f56a9` |
| 323 | evaluated | Lasna | `0xf3f390ea48af2fb4dfc1201002f54854d55c5ee34ef5c55190a7b7cdc02cb1b7` |
| 323 | noTrade | Lasna | `0xf3f390ea48af2fb4dfc1201002f54854d55c5ee34ef5c55190a7b7cdc02cb1b7` |
| 324 | opened | Lasna | `0xe9048d17ea77a0c5f2631116123072b7f03390dd31f71b6d6aeb52aee61e8294` |
| 324 | requested | Base Sepolia | `0xb9ce0545399103476ae029dd9b6c7adf3869feff435b821c2bf09f507ed8bf2e` |
| 324 | posted | Base Sepolia | `0xfdc3fe032b65120f43b84a414505df6bd3f3d106f44548bdfc0e464b6227609a` |
| 324 | evaluated | Lasna | `0x10b4782472b403f0ab53cdcfdda1a6348319a77a74da36ff89aa9784409b4f52` |
| 324 | noTrade | Lasna | `0x10b4782472b403f0ab53cdcfdda1a6348319a77a74da36ff89aa9784409b4f52` |
| 325 | opened | Lasna | `0x5390eaeb78145a981110cce45f710b3dd1bffe903d322f63c350c5715cfb153f` |
| 325 | requested | Base Sepolia | `0xad28d12ef98dce60d899fe365d21c956950e83819d5889b09df5cfe5f5924506` |
| 325 | posted | Base Sepolia | `0x9e62a3c7183af8ea3a397aa701288af1628a76c42fcc8ae635dd72a10fd95abf` |
| 325 | evaluated | Lasna | `0x4fa9f6aed8d864d0779e485674d18dbb8e7c25f6cb8d0ade4ddc762811b29484` |
| 325 | noTrade | Lasna | `0x4fa9f6aed8d864d0779e485674d18dbb8e7c25f6cb8d0ade4ddc762811b29484` |
| 326 | opened | Lasna | `0x0d7091e352b2b529e9c24b82ba707f955adce9d72740112d5402af684438a566` |
| 326 | requested | Base Sepolia | `0x5cdd2d5c146ff16ff05d2197b9899403dac3ec014731fa3f264e9e51d167ea75` |
| 326 | posted | Base Sepolia | `0xc998edc52efefbcf4a1a6a8ee6d01dc1afa22219d14c5a097c876d608cad3ca7` |
| 326 | evaluated | Lasna | `0x5304211d717bd15fc2bafa25ea410083f0e7edcd28d5edef851c29958d8d4cf7` |
| 326 | noTrade | Lasna | `0x5304211d717bd15fc2bafa25ea410083f0e7edcd28d5edef851c29958d8d4cf7` |
| 327 | opened | Lasna | `0x0266b6c21b914378a13584a00a02cf4e0c6d47f6068e6a8560acd59feeb93b92` |
| 327 | requested | Base Sepolia | `0xad8b6a88a252dd4dda6604c94423e39d834f890a394ad3a9a8727adf0d2184c0` |
| 327 | posted | Base Sepolia | `0x6a9765b0990da92f007a11b2f8af680af4874ebe3e02d4774f03671a1edbd165` |
| 327 | evaluated | Lasna | `0xd146e5ad00e52553ec86df75379bb0e6655773721c5f421dc8bbcf2715c79d18` |
| 327 | noTrade | Lasna | `0xd146e5ad00e52553ec86df75379bb0e6655773721c5f421dc8bbcf2715c79d18` |
| 328 | opened | Lasna | `0x11f1393023d2a2da6eb5e97dd47977a3dd6a61246804bdc229bbbd7fabc07b5c` |
| 328 | requested | Base Sepolia | `0x6befc989b9b7e3871cb85a533ad474fa9edf2f516a72f8ad0579716503eb4026` |
| 328 | posted | Base Sepolia | `0xeab162c4f11775308c315a57477242d81d350b8a23f600f9e27fe2d991ffaffb` |
| 328 | evaluated | Lasna | `0xdf7e2ef7faa1b7e8da2b4756ac130ceaa94275368cd56adb9cdd3e9026db1520` |
| 328 | noTrade | Lasna | `0xdf7e2ef7faa1b7e8da2b4756ac130ceaa94275368cd56adb9cdd3e9026db1520` |
| 329 | opened | Lasna | `0xd22cb752447ccc92d15da0888e68d67158f71507e39957c652892ee419b29f4c` |
| 329 | requested | Base Sepolia | `0x5ed73bfe69fcf93a43c15c5aa128795d22c4b003a2f47c507eee125e37c8cd13` |
| 330 | opened | Lasna | `0x4770a3306b5d9444d3e0ac31e8d2e4e6211d68ce49f2dac1bfb85ad268d030bd` |
| 330 | requested | Base Sepolia | `0xd92c472d7c1835fa80efa3372bf49d0780138d49e9e33bae5a06bcf8f3316875` |
| 330 | posted | Base Sepolia | `0x9de05d4d3c5bac29620a8bf38fd0612195016471de90d12a3dd88a45ff10e446` |
| 330 | rejected | Lasna | `0x96e2eba23fe0c920deeda3de4f9a5de5baa29eed59c786d91b7d965f87ae9924` |
| 331 | opened | Lasna | `0x42bd66daa74021cfc3032040900954d7290dc5237925327de8ebf96682ba2753` |
| 331 | requested | Base Sepolia | `0xe2623d508aea130a68dead96d9763208d4c7068e34c47a15070dca9fa13d9dde` |
| 332 | opened | Lasna | `0xe611b4b98045237918110e3eb319e291f6c56245c282220b3f36cfe2c875fad4` |
| 332 | requested | Base Sepolia | `0xd36cfe0c58d765bdb4e6fa4e33e900d4f4847dc4a42f1420b9659ebb2f68e3ac` |
| 332 | posted | Base Sepolia | `0x7d4596cd82339537b707284eae2e9b4c7b19362a7ff0ffb9852f6ce21a6d85f7` |
| 332 | evaluated | Lasna | `0xfe8c5054e1262e1417e5a2ac323cbac7eee032d371aad2599870708cf8b524f3` |
| 332 | noTrade | Lasna | `0xfe8c5054e1262e1417e5a2ac323cbac7eee032d371aad2599870708cf8b524f3` |
| 333 | opened | Lasna | `0x0644515de49c3a0758b8d702272875537f8b22b2a07dc50e114b8deadd5498b7` |
| 333 | requested | Base Sepolia | `0xf1ffb3810cdcd196b5cf5ff1e6f6cd0389815c69378f54790f401dd0e92d52f4` |
| 333 | posted | Base Sepolia | `0x2bb44f92b88b47fc0dffd3a82614f1ed22753dc1867615df7210f18edc7bb570` |
| 333 | evaluated | Lasna | `0x9d2210434fcd2c63dd8afcd86b5da358b6c55d59db3cd52dd625f34b17dc1ec8` |
| 333 | noTrade | Lasna | `0x9d2210434fcd2c63dd8afcd86b5da358b6c55d59db3cd52dd625f34b17dc1ec8` |
| 334 | opened | Lasna | `0x1813ff225a3005e99945d4ada5bb45b5a583c53e5e74ca1cf73769639beac2bd` |
| 334 | requested | Base Sepolia | `0xeea11cdf7fbaa4b392b805b96e17cc70193a4826788acb42c04bb2bf242a4f5f` |
| 334 | posted | Base Sepolia | `0xd567a53abe59dd469ee612a8d98c2dd81eddbc10ef3b8436bd1309bbb6d3393b` |
| 334 | evaluated | Lasna | `0x403f4be9fffd08c91689f41f67a06abe659928d9f4b4cbdeb488398d2c2fecda` |
| 334 | noTrade | Lasna | `0x403f4be9fffd08c91689f41f67a06abe659928d9f4b4cbdeb488398d2c2fecda` |
| 335 | opened | Lasna | `0x1399cebfcb2650f66be1956484ed287f3276d8f552db7efa86a3bec88b4d4627` |
| 335 | requested | Base Sepolia | `0x2dd479ee3fbc439d450889784a9142fa8b673fd0d07d3a9709b80f8e119edba7` |
| 335 | posted | Base Sepolia | `0x0fb3504b9b266ee8725303b031841112cd666dc1e59ca99860f994912d80ec86` |
| 335 | evaluated | Lasna | `0x65f5e9a101075e8217d2a46ecd9363e0226e4876e0241b1880bf9d785279045c` |
| 335 | noTrade | Lasna | `0x65f5e9a101075e8217d2a46ecd9363e0226e4876e0241b1880bf9d785279045c` |
| 336 | opened | Lasna | `0xa1cf7d9b1d9ecb1c5d4a50253d02f6ac585b12edf49fa296fc89feadb5f1d97c` |
| 336 | requested | Base Sepolia | `0x7759f13f6d786a0ac1c36d8fdc7197ae505f3bf30c7e450b9b43336023eb2d08` |
| 336 | posted | Base Sepolia | `0xd20d400b0eb8bdb31d0732cf0c4ce443ec8ec29ae68e7c522f9d94f6138265cc` |
| 336 | evaluated | Lasna | `0x0eaa8cbc40e9279abb79e5ff6dc5b8ec36c6d62725184d60f243b612a9d86193` |
| 336 | noTrade | Lasna | `0x0eaa8cbc40e9279abb79e5ff6dc5b8ec36c6d62725184d60f243b612a9d86193` |
| 337 | opened | Lasna | `0x104eb24009c15321522f0fc26ff95ca89ca1d4b587e8d0625124dd0c11059b28` |
| 337 | requested | Base Sepolia | `0xedbf0ae4fbfd2afe858c7f04e5f66b37de560a7a31c65bc7ea3d706e87c53f3c` |
| 337 | posted | Base Sepolia | `0xa3d9615c023048b10600565ad290fef7ba508cae5a857fcf53e7a5563dd15563` |
| 337 | evaluated | Lasna | `0xcdd53d3bd3514c7c3a9d2c635a0a7e4de4219830bca28363dac5779733820044` |
| 337 | noTrade | Lasna | `0xcdd53d3bd3514c7c3a9d2c635a0a7e4de4219830bca28363dac5779733820044` |
| 338 | opened | Lasna | `0x4ff1421a200c0a81d78415de69db652e8dddcbbd7c9e2d1b19a70c772f627fa0` |
| 338 | requested | Base Sepolia | `0x86722a52253773b96817c8850d9f7f47ff5fbbd3170157cac10acf14dee94878` |
| 338 | posted | Base Sepolia | `0x5eaaad3576ea4879e12fd8e79b6252d14450750e1f1fbcbe92ece2f2271e23c8` |
| 338 | evaluated | Lasna | `0x9266e6763f5e5f3dcbf93f6bd533057c7b059f7dfcfe83f649fd53778a2e10ae` |
| 338 | noTrade | Lasna | `0x9266e6763f5e5f3dcbf93f6bd533057c7b059f7dfcfe83f649fd53778a2e10ae` |
| 339 | opened | Lasna | `0xe392baf0e9a0a3d67f79918c7939c3913d556c0c01da1b142dcccb7d2179fa0f` |
| 339 | requested | Base Sepolia | `0x1fb3292eb0ec0b849bec4a1dc3d7e672cb244acf924227848a4392638b1c37c0` |
| 339 | posted | Base Sepolia | `0x33c9c6529a0ff8f97e015ff6dd7a38063fc774b27a22e5a487346296313d0f24` |
| 339 | evaluated | Lasna | `0x137f68b9c180d96d305305770106d2da16544fd3c606f3a6d120e4c309a550d0` |
| 339 | noTrade | Lasna | `0x137f68b9c180d96d305305770106d2da16544fd3c606f3a6d120e4c309a550d0` |
| 340 | opened | Lasna | `0xf226bffd38c9d7dbde38d688a11191db9e8231469222e02c636325a1a2f8a7ef` |
| 340 | requested | Base Sepolia | `0xa7b78efb861e2827ba6abbd43c7dc34280e954af4cae2c6c5d6784a6f02d8cb0` |
| 340 | posted | Base Sepolia | `0x3bb9f4a09c043886b0e29857ed5955be7f9fd8b87c5f320cdb2c3b51433801b7` |
| 340 | evaluated | Lasna | `0xf848f99449cbfb8258e7f7cfaa24781bc3bac9fbd45c0b899b5b5fdff34912e0` |
| 340 | noTrade | Lasna | `0xf848f99449cbfb8258e7f7cfaa24781bc3bac9fbd45c0b899b5b5fdff34912e0` |
| 341 | opened | Lasna | `0x5559dff47e8c04a5d510cd8d31328b417495f124ac5fa7b895f0213d35c0d26d` |
| 341 | requested | Base Sepolia | `0x4ff63144670095cccbd8643a752a0330b999f3e9b00e41e54ce8d07395e7ec8d` |
| 341 | posted | Base Sepolia | `0x52d748ded331568c664040636e09fb2638e800ee5170533b4ca3e7bccba2393f` |
| 341 | evaluated | Lasna | `0x5feb1676c7030ae01afff31f9277673297bf716943f8f1d9d0baec519a4010db` |
| 341 | noTrade | Lasna | `0x5feb1676c7030ae01afff31f9277673297bf716943f8f1d9d0baec519a4010db` |
| 342 | opened | Lasna | `0x6deca31b7eae2daaf60cbcaf6b88028e97914bfd6823383900ecee1dddee4250` |
| 342 | requested | Base Sepolia | `0x8cc66ecaa369ba005a6ab8f4efad8ed64b08135dd27cc788d0e158dabc54d33e` |
| 342 | posted | Base Sepolia | `0x9e247bac32b4fd7fcf692c2299fcc5f498e036b96d8b212f508330cd6ba901f0` |
| 342 | evaluated | Lasna | `0xb4e5c5168944a93503e45c75f621a91f8fba7b246d440882996c84cd1c0b74f1` |
| 342 | noTrade | Lasna | `0xb4e5c5168944a93503e45c75f621a91f8fba7b246d440882996c84cd1c0b74f1` |
| 343 | opened | Lasna | `0xb4b4063e13a51dc4c4857b57fa40e926d43d4283e3ec569831161e1fc8387d70` |
| 343 | requested | Base Sepolia | `0x8061ea917cafea9e1254a863e53b842e6489866c6ff230ae884d63ae1ef2da9e` |
| 344 | opened | Lasna | `0xa6ec251a75cf9de323f87cb916124e474d23358626c376ddb09c2fc9e3d24644` |
| 344 | requested | Base Sepolia | `0xac8104c8cf3e1591b47a6e44b354356671f62747b8e90d5e845b65221931ac18` |
| 344 | posted | Base Sepolia | `0x316d9dd2b65f0acff9204d6a3fa8852d05290cbe51ce53a194fcedb0039d4bd3` |
| 344 | evaluated | Lasna | `0x29db7886aa3c4a9f6e1a1bc0d4d1f7a352102f465037d500738cfe99e6ff74c4` |
| 344 | noTrade | Lasna | `0x29db7886aa3c4a9f6e1a1bc0d4d1f7a352102f465037d500738cfe99e6ff74c4` |
| 345 | opened | Lasna | `0x755164051f8c0c6d0b3c1fca5b154732407d50dd777a22b7d662e0df40016f73` |
| 345 | requested | Base Sepolia | `0xb6f61dfe687f509132548078ba174b2b364ca33ed7ff06282543f23403843b61` |
| 345 | posted | Base Sepolia | `0xbace4c58c0994fb7f5ae9bc3bc3bf45ec805e09cfc82da6a7688dfae85dc2576` |
| 345 | evaluated | Lasna | `0xf71e9ac35bb84b2261c3ec741f9beed4a4005846778e32e8df572d49d3f43f69` |
| 345 | noTrade | Lasna | `0xf71e9ac35bb84b2261c3ec741f9beed4a4005846778e32e8df572d49d3f43f69` |
| 346 | opened | Lasna | `0x902dc9076c90c92383377642bb57e12f626a22d1dcb0b51fc6a786200de67bd2` |
| 346 | requested | Base Sepolia | `0xda81e12a6dc0f08261dfc9f45c4eb1d0e0fc122bb6346d0eaaa0c8bc59bddeab` |
| 346 | posted | Base Sepolia | `0x488515f3b5938afb4966d948c038af2a44f14cc9b491faa2190a42090ba8ad75` |
| 346 | evaluated | Lasna | `0x21c106b89143cd2037377958c840c2cac79a0df4ec6f0843c81ce152a2eab850` |
| 346 | noTrade | Lasna | `0x21c106b89143cd2037377958c840c2cac79a0df4ec6f0843c81ce152a2eab850` |
| 347 | opened | Lasna | `0x1170b4c5ac6cee92b63d9913c1cf6cb7acb1eb68eb8cda31a8085584c1fd6387` |
| 347 | requested | Base Sepolia | `0x727ad03e8db6280ef3797ef707543f9ea34b26524c61a45279288b634ca8f176` |
| 347 | posted | Base Sepolia | `0xcf7db185255bf614b6d0048872577613ba8a11cd31449d5927938d5721bf2434` |
| 347 | evaluated | Lasna | `0xbe28bf0d473c99059c9ce83665227bffad582e15cd0e8c68207360f34f67aa9b` |
| 347 | noTrade | Lasna | `0xbe28bf0d473c99059c9ce83665227bffad582e15cd0e8c68207360f34f67aa9b` |
| 348 | opened | Lasna | `0x902a7e8cddc627e9404d2d6c2d1c1129cdb1ce83a1cbf281a67d77daf2ba9e30` |
| 348 | requested | Base Sepolia | `0x121484fe603e70f7dc153f8efb3885f9f44b4cf7961b7eed783f3de959a497fd` |
| 348 | posted | Base Sepolia | `0xa795116a187fdb35a7ea18ef817569ccd4570857dc78ab9ef3a1267e81fa1ea6` |
| 348 | evaluated | Lasna | `0x6d42c70817e15d2008ab5efc71083915eb2b6419a7647071cc1b7833447e17de` |
| 348 | noTrade | Lasna | `0x6d42c70817e15d2008ab5efc71083915eb2b6419a7647071cc1b7833447e17de` |
| 349 | opened | Lasna | `0x19252d7771e1809e7b47bc5e6a952589cf1fc898c9840a0a8e442a2bc78d2c1c` |
| 349 | requested | Base Sepolia | `0x0340d860a68a1b250cef592d312b1c8571708cb1098b24e2b7b5a7a495fa4387` |
| 349 | posted | Base Sepolia | `0xec43eedd9dbd9e98c741f08f6c6cf1d856c40d551cec0fb8e8feb34c03ae135a` |
| 349 | evaluated | Lasna | `0xc0866cd303bf927d8f520dd9f52b95e4fcee397a9f290943012af6892de04c9b` |
| 349 | noTrade | Lasna | `0xc0866cd303bf927d8f520dd9f52b95e4fcee397a9f290943012af6892de04c9b` |
| 350 | opened | Lasna | `0x4bf378ede7d0f5aba41f0fb41879370424f588df08f178a4a6403f184b4e79b4` |
| 350 | requested | Base Sepolia | `0x15a1afb32cc52007a0fe6678abb78f2a02916397feb61c85f7ab548ca6f87d66` |
| 350 | posted | Base Sepolia | `0x5e8b58e2398b93b8575a42d3da50951b16033544ff694b5588d5d1eb345ef118` |
| 350 | evaluated | Lasna | `0xdd86eee6d6185be673bf1d4161733f109f5bf2771b4e0d482c55d9f27667eac3` |
| 350 | noTrade | Lasna | `0xdd86eee6d6185be673bf1d4161733f109f5bf2771b4e0d482c55d9f27667eac3` |
| 351 | opened | Lasna | `0xbe82096d794bc5f9ea81de94a8d0e6f9b2a9b4df5d5a6ebea252c3534a60fb8b` |
| 351 | requested | Base Sepolia | `0xba1f03ce4c5ec7fff91771fd00df1d2dcbd12b18fae5bf9a99122332b8caa486` |
| 351 | posted | Base Sepolia | `0x1b19c5649c7080a8e47b5bcf1c42a325c8164cb39e608a66151a5f8c4ca1aa3b` |
| 351 | evaluated | Lasna | `0xacbf755f4336f6ce55a3f4e509e3a17f49be808b690cf04687242076b06b41ef` |
| 351 | noTrade | Lasna | `0xacbf755f4336f6ce55a3f4e509e3a17f49be808b690cf04687242076b06b41ef` |
| 352 | opened | Lasna | `0x4bbd3eb97dcffd2236415c1b3a74155268d38ec7653db47f4d2b369c497fb6f3` |
| 352 | requested | Base Sepolia | `0x30775d33b930c91dce24e2990f532ff3b838fe97ec0cf30206b5a6f8154be578` |
| 352 | posted | Base Sepolia | `0x7475f47c6feceb0af050c1668f0680ce6cdc6889bf5989da7aa03e0d351a5836` |
| 352 | evaluated | Lasna | `0x52a22962ef93792fcaf8e5176f8152b5b70ecfb6089d0c9c764dfa5f1934fd99` |
| 352 | noTrade | Lasna | `0x52a22962ef93792fcaf8e5176f8152b5b70ecfb6089d0c9c764dfa5f1934fd99` |
| 353 | opened | Lasna | `0x3d0603da3f8012b66bb6ea840ba40779da04bb5a85b0578a8ad6e1b37d41b9d9` |
| 353 | requested | Base Sepolia | `0x4e6151b8d469bc2d4b88d6e5023f6ca31d1155b0a5806e5ca7e482a134c17bd1` |
| 354 | opened | Lasna | `0xa8e9fdae973f33f9d23421ae7d5ed8a947ba89d6211eaad339d29552c4c880af` |
| 354 | requested | Base Sepolia | `0x4b5351d60b32d1f378bb99551cdc133c94d5363a580bd79da5a5caa5b086749f` |
| 355 | opened | Lasna | `0xd807ff229bcb3d54e89df935393486bfb92c63f7716252ce4fe19584330da484` |
| 355 | requested | Base Sepolia | `0xc67572d3f191ee0242d0651236c4246e81dfa0ce883fa28ba6de5f91034323f5` |
| 356 | opened | Lasna | `0xab4439739ca165ee89595c3d3c7b9848f47355ad682de468925f115767130c0c` |
| 356 | requested | Base Sepolia | `0x4dff2f3506080870f3e75cec9a7bf04af0ff474fbcc9d12f0d526a700f8fc7fc` |
| 357 | opened | Lasna | `0x306dd6092bb7465bfbcdb1c8685161bfba2797a859d76b6e37e5b7f74dedbb56` |
| 357 | requested | Base Sepolia | `0xdaa8cae2fc288aa6e468d65a13a110bd3d9b819f48dc555ad53d94700633d006` |
| 358 | opened | Lasna | `0x765d2b2aac8ef7f8fcd9f5e9afcd8a13d4fdc4fa9a75410746e2bc32170ea6b7` |
| 358 | requested | Base Sepolia | `0x54f8340fd10d7145a97bc60b21a1da86148a7c5515a15220d7ae714e8bbe712a` |
| 359 | opened | Lasna | `0x6c277f75c68da3860ef6c0df18ba250cef09523cb3ee8c5b82f94673a80c59c8` |
| 359 | requested | Base Sepolia | `0xffa70f9da831c91b413056a80933d8d5cd9384de276f486b7dd260df01882129` |
| 360 | opened | Lasna | `0x45ab72680d1d2af5aa226d10c8601da59a5bfdabc3aaa5468f2ec1197a0d8d27` |
| 360 | requested | Base Sepolia | `0xfdf3472a717813f1925e8e6dca7ec542e1d87140fd27775811dd02a4d384ab58` |
| 361 | opened | Lasna | `0x8ce537958ec1841d14e5af3b4da30229fe63e26c4f891529406735be4ac5b3ed` |
| 361 | requested | Base Sepolia | `0x70e3b8a24103967fb797663b93567bd23fe9c9b3a217e0d9f20b5183f6559b8c` |
| 362 | opened | Lasna | `0xd59b3e1d41b55dfa02e3e93e99f7d6d67e9725ca176f2a8f6a4c8a66545e3129` |
| 362 | requested | Base Sepolia | `0xb4ccf5b3dc84cabaa4f3b15b16387a69b51060e076d47ea350ef6796becf613c` |
| 363 | opened | Lasna | `0x7cc63ed51a3a3c660b8db70450f73c1d6d172f909458feed2c4619f524a08a6a` |
| 363 | requested | Base Sepolia | `0x03a0fc13e03054464538dddbb6f18e79986cab1eeb2261ce1244e235c0edffbb` |
| 364 | opened | Lasna | `0x1ddbb32a6b21aa9c6a0cfbbda5d4694b9b95bb2870d2b522cde2005589e555f0` |
| 364 | requested | Base Sepolia | `0xbf418b5fe17e491fccb714051a3882cfe46018e5722f4fd2fb6c3f649ca1a878` |
| 365 | opened | Lasna | `0x88a2dd7eb100995ca3bdb7cc6b064f7ba7674b26bad94f9d602621e8b0ec7ee3` |
| 365 | requested | Base Sepolia | `0x27dbb62759901394747a1d53451ed7bb9d5887b4d87492c62ca7d8d00f04f791` |
| 366 | opened | Lasna | `0x436f34e3d9b2be0b0e0328f6cf1c0d2f98e8994c2038da3e37fbeeb0eb4664d2` |
| 366 | requested | Base Sepolia | `0x490b05553f5d2ae072c868315fc7fae5f0feb686588cd2d73948f0ed12c8c042` |
| 367 | opened | Lasna | `0x4d6812228260034eadfd1e93fffe65bd46944fd57b5f23ee2deac697341efa9f` |
| 367 | requested | Base Sepolia | `0x235896e235aed11d6b5ad68bfa88588a71061396ef4345884b6f88650b315799` |
| 368 | opened | Lasna | `0xf8c06a4a5b3f33406af7fb49acab1c65db51c5722f0eb6c6f77532e36a96895a` |
| 368 | requested | Base Sepolia | `0x63dc154782efa8af1145914baa287b032279386fbdf1d7e8ad4d5c2921b74d1a` |
| 369 | opened | Lasna | `0xd2c5737829c8678f9863607ed32769bdce4c9ed00f17177e33e11e7da2efac0a` |
| 369 | requested | Base Sepolia | `0x5cd8f001d69f6427536b05191407a04f78aa11650b29e8006e145e291db4fde6` |
| 370 | opened | Lasna | `0x8dbe44a34029b506a309c08682f3970aa043200ca2963aa8bf2b450faca0632d` |
| 370 | requested | Base Sepolia | `0xc0e255424fd91cdf1bda575bf6a17d77b7c634cb42f1d70f34fb70f976ee09bd` |
| 371 | opened | Lasna | `0x315c719987bad7960da28aa1e2940ade78b207ff50d4062346f16694c9eecacc` |
| 371 | requested | Base Sepolia | `0x964b51420b4f0cfec1f0ee3a85b3989fa515702b5453f3f14d7c86f025c1deb9` |
| 372 | opened | Lasna | `0x4a5a2ad6a67b7228df18a5f28e3c9020db9b66cfc0c38b062a4cf0da86054dc6` |
| 372 | requested | Base Sepolia | `0x66c6ee5cd0f0f0e0faba59ff8fac7e1a6e5d0cb5703eefc8a0d042ee24d2bfbd` |
| 373 | opened | Lasna | `0x1c54a9396628d9601b22c01b0a773793448e84a4e5a69dce9a2e04e787c023ea` |
| 373 | requested | Base Sepolia | `0x9f063561041aac3a0814b928af29e35af44479f3d2763b2d488f425dfe54b1f7` |
| 374 | opened | Lasna | `0x7700a164c66c59a7417349716f4f8959d7723800fe97b9557ef3dc47b29f75e9` |
| 374 | requested | Base Sepolia | `0x3f9ba1c9264de7572bca2f8b4c4a3862b1f4a7e6de2823874f75c9f98df54683` |
| 375 | opened | Lasna | `0xf4bc58344f21498a97aabf55ed07ba2658e0deb2ec50ea2df1762209bbc9cc92` |
| 375 | requested | Base Sepolia | `0x6cfafeaa12d98e0eacdfdf4a0e90449c0ce311c7258ad472b80bfb68fc26936c` |
| 376 | opened | Lasna | `0x7f53fc6546c8621af7b30edfcdc035a8247566d94d8ede514fe25ed37a12b553` |
| 376 | requested | Base Sepolia | `0x8fd2ec8169165fbcb9a78482cbbc8771052b5da480850321dd0d0dfe61978615` |
| 377 | opened | Lasna | `0x07915d2815a4b2febd910beb0b4acf82909cd5f9005ca0eea108c49b25201fc3` |
| 377 | requested | Base Sepolia | `0x48901582a6c52c4c392bbdf09a98d1660b6f7b77b21a7e117f5be68a0118d116` |
| 378 | opened | Lasna | `0x1a41e059cef9a059561a18439dcdbbb92b54bc1bc26f1102190bcefca5b7bd54` |
| 378 | requested | Base Sepolia | `0xb3df0325d8ae18d661082b220231404905688664b5afd76f0d0ad0adfa246ce9` |
| 379 | opened | Lasna | `0x22047467516878f34f2ed788654cc30f7bb0152fa0b2640352493fcbbe87e496` |
| 379 | requested | Base Sepolia | `0x40e8ee9bd594cfaa4e417df16ad07392e404ed4d56bad9e1e4923dabe02dc3cd` |
| 380 | opened | Lasna | `0xf1e4152d7bf8d63fdf492d1425ad00d9a69e3bcae8dad2dc04a7c2aec243b143` |
| 380 | requested | Base Sepolia | `0xc0e6177e9bc2aa502e8417a581b8ce5c796842083d4e437190ee62ad046c6c07` |
| 381 | opened | Lasna | `0x4d3b52e6aab5f45a1ba5b19cd6894d0241276c3f393f920fdfc777e04f1f2e81` |
| 381 | requested | Base Sepolia | `0x7f46aedda839f7bd939da9a1e1fc8abe3412ee2731ab6ca9fb5a36c1553c3687` |
| 382 | opened | Lasna | `0xf019c9767c5440e9692ab3485d32888fa74d548e2c7e55a424d8a32f26f10cb3` |
| 382 | requested | Base Sepolia | `0x01f7a912f352b77481044b12f9fd5d3227ed811b8c8155207a977008b212a9c5` |
| 383 | opened | Lasna | `0xfa31bf2dda1620e93e41529e35d1267e58ddb110a3f8d1ec3428119ecb4bb164` |
| 383 | requested | Base Sepolia | `0xf4484cdcecbe4388c85236879443eb7c53270d2f2d0c7b8524e918dfcb139ed9` |
| 384 | opened | Lasna | `0xb4c52aa79385aa90ddba14de55acd4d4b5257a72ffeebb0668aeb9994f049b9c` |
| 384 | requested | Base Sepolia | `0x6cb40644c485c8e10b421cb279cd6317c31b417dd283dad5244410c411806787` |
| 385 | opened | Lasna | `0xe664e8b6837636a841afd833311eb3509c4d532c8a040331c6a79f588b23e04e` |
| 385 | requested | Base Sepolia | `0x6e3e15eb9a6f5839de742034197d552018c53ed5e1d759654198fc7680a23359` |
| 386 | opened | Lasna | `0x66f2f52a9e143dc94a0bc1c6dc851543c3e0e3c2d93384ec49e64f5478bc60ae` |
| 386 | requested | Base Sepolia | `0xedf054f641d4d31fb763f885775dac65ef0c14168a7e3de30d2ce23b30a0c9d5` |
| 387 | opened | Lasna | `0xbc8ccc291a12d0542d30521e9998cb17b5ee326812a1a3c79108a260b6a77d5f` |
| 387 | requested | Base Sepolia | `0xdb6c8e334587860e0224fc820a6d05412d3c5970b1204e25052cdd1ac4f96627` |
| 388 | opened | Lasna | `0x5edfa87d9c73fec281ac5fce592448f07a221a4f862a90078cb5117303ecaf0a` |
| 388 | requested | Base Sepolia | `0x9987ab6b53e8abecd324dd5df9d439349a94d17255f066a49e63d652b8fb2ddb` |
| 389 | opened | Lasna | `0xa9a69b165b74c2afd92cb60c08c160a2952aa92f207a0ed685b3b7162c189a95` |
| 389 | requested | Base Sepolia | `0x89f880e59f9f361974514514958975dac0ae8a10ef8e4f176e07830605057fe7` |
| 390 | opened | Lasna | `0x5eb3a31aa1e547db74a4f8e67bc23c816dbf03ffa687bd456b3003409353feb0` |
| 390 | requested | Base Sepolia | `0x46ca2ab622ab6e9944d008687dcd1e86ad48f9666dd28766746bf5bb6e0824eb` |
| 391 | opened | Lasna | `0x4355025cbc300514104ec600b5c87218f2c3f8ae276c9bdf76ebc840f89715c5` |
| 391 | requested | Base Sepolia | `0xfee0ae68b69bc46528f397d4701d9edca838c7afb64ca74ecdf5d4c7b4d7321c` |
| 392 | opened | Lasna | `0xef3aac7ceb523f6004a0d850a97da8f17d9660ad859ab97516a6051ef72d8d5a` |
| 392 | requested | Base Sepolia | `0x0dd99453730150bf003c3c2e5a762237f9172b6ee0fed77ccd7eae16fd5b348b` |
| 393 | opened | Lasna | `0x9e9fe95bdd747bde84fb543894c27e1e9051792d072d950bd052ec6e8bdbe211` |
| 393 | requested | Base Sepolia | `0xf08f19152df5135ecf32f07a4b338015a9f090c01a7f719ff1557dcc23095484` |
| 394 | opened | Lasna | `0x62ee8971e0937a9e498e8e46c82bc0bc66db7c060d599a58a08cbc1115a88201` |
| 394 | requested | Base Sepolia | `0xf45e9dc3ed4aa7118e94597355aee4de0b5c369af3aa4aae0f77204dbee049db` |
| 395 | opened | Lasna | `0x672316d1d80d2162c71e87e300722c21776612a1827588eacdaa131b76da2739` |
| 395 | requested | Base Sepolia | `0x7bafafa03ae83f3de91879ef09163c88431540005c1044908433baa68e21679c` |
| 396 | opened | Lasna | `0x7087fe9d9c63a3cfd36aead63cf818730029b35907dca843ec538b95f6dd7b10` |
| 396 | requested | Base Sepolia | `0xdc176254110e5113ba8c85332a3d7598dd8d40848f581e78ae1bfc3a05489e87` |
| 397 | opened | Lasna | `0xc07eab7bd1b868765c23c17d85d5738f376a5a6b25f6fe01a2d58d45eec2fd5f` |
| 397 | requested | Base Sepolia | `0x4a81f8816c44c6dc6da7c7c78198e42313567009c2ac33870b113f8d1d3799d8` |
| 397 | posted | Base Sepolia | `0xc57c687373e13920cf24ae913a225670602685fddf4d7cbe38fc8537a66317e7` |
| 397 | evaluated | Lasna | `0xfde710d83e7fa0f7cd7dbb1a0e8eb4ff87d4a67c45c1d9672b1daeefc017dd45` |
| 397 | noTrade | Lasna | `0xfde710d83e7fa0f7cd7dbb1a0e8eb4ff87d4a67c45c1d9672b1daeefc017dd45` |
| 398 | opened | Lasna | `0x21d72bd12df4527eae735a85b5b1c6e52bd2b70d5932e38bea8651477cf11aa3` |
| 398 | requested | Base Sepolia | `0x85d304930b8065d2de23110e995e6dc1fc70348a055cefa6b3a1b975ffa0c3d1` |
| 398 | posted | Base Sepolia | `0x01e6c8d2d7832ab29bb51490945df3620646c6719bc44a22a6f9dcaa0c57bb7f` |
| 398 | evaluated | Lasna | `0xe97b518e23ec0e728735232dba056664dfb380207ca4830d96c9e1fd329aa028` |
| 398 | noTrade | Lasna | `0xe97b518e23ec0e728735232dba056664dfb380207ca4830d96c9e1fd329aa028` |
| 399 | opened | Lasna | `0xa7e51d2370a50646cfd84fc31fe2d4464d8f5f74306c905bafd6c04928282387` |
| 399 | requested | Base Sepolia | `0x3af55ff3c95018d3fd0ef0fab2acbc4f0c7b6e0391d56f01c3408f8e3c6c796a` |
| 399 | posted | Base Sepolia | `0x023a202e3eff489fb722cf238e596b15b26d7819ef211e2af762f19fcdf4e81a` |
| 399 | evaluated | Lasna | `0xde68fefc0862be2af9190906c6bec12e04dd232a4f322740be3277b3f3c7489a` |
| 399 | noTrade | Lasna | `0xde68fefc0862be2af9190906c6bec12e04dd232a4f322740be3277b3f3c7489a` |
| 400 | opened | Lasna | `0x918f5aa67fec917b245d8d45d0173c90230420804fab309628c48cf9d644f0e8` |
| 400 | requested | Base Sepolia | `0x13f311bebd8982ab3bd64c0263d662a72a683eda6388ff0b45102867cf121eca` |
| 400 | posted | Base Sepolia | `0x9bdaf3210964ad2b20101ac324e366791ba6a69a1173ec5479cacc2f368c7a24` |
| 400 | evaluated | Lasna | `0x9e734b6f3a317d638990b0d41526130650719337acf537d946740dad8e12eb0d` |
| 400 | noTrade | Lasna | `0x9e734b6f3a317d638990b0d41526130650719337acf537d946740dad8e12eb0d` |
| 401 | opened | Lasna | `0xb388c8bec445aa821fe9baa40bb25865ad24a54a7327bf3449650d85b03e6ad6` |
| 401 | requested | Base Sepolia | `0x9cefa0c9837a1b0d7194789b95c15127c8efa3b4771210cdc4342d1969d11470` |
| 401 | posted | Base Sepolia | `0xc6881f5ac724541bd6124888d782f5d40a22caf31c9475ca61652f8495b9b1e1` |
| 401 | evaluated | Lasna | `0xeb621da85ba4ef67e69faabf16c636b69833fb829dd05a29c985092ef2eebb6a` |
| 401 | noTrade | Lasna | `0xeb621da85ba4ef67e69faabf16c636b69833fb829dd05a29c985092ef2eebb6a` |
| 402 | opened | Lasna | `0x77a4aece790ea4b5cc1ba297f2b33c9807d00f07f9bd9cdc79e4c0262c47ac73` |
| 402 | requested | Base Sepolia | `0xccc627cba0835012bae3f5dc6caea61329fdd6ee24980675683c993a10742e22` |
| 402 | posted | Base Sepolia | `0x2643f63ceff70d4be1c7bed5f6c225ebce42154489a751cb7b9e00c91ed23478` |
| 402 | evaluated | Lasna | `0x175b899a90ae422eabc2b3962edde3a392d7bbd473f306ee38aba7801d8e2258` |
| 402 | noTrade | Lasna | `0x175b899a90ae422eabc2b3962edde3a392d7bbd473f306ee38aba7801d8e2258` |
| 403 | opened | Lasna | `0xb38aa51aaaa1638cea765490c740fcd223b4d6ef979a49d0eb903d5919221ae6` |
| 403 | requested | Base Sepolia | `0x4bee6f7b33e59e5cad94461257a8e223328c29bc0a8ee6a8ba33843976333303` |
| 403 | posted | Base Sepolia | `0x60348de00d1f7bbf0dbb72dc5dd9a3ea75770442846fa7715f1f4001d993b792` |
| 403 | evaluated | Lasna | `0xdd8e5abc4414448f477b7da1e9fdccb1b48413c47b31aaf156f9c4a0cdbe199d` |
| 403 | noTrade | Lasna | `0xdd8e5abc4414448f477b7da1e9fdccb1b48413c47b31aaf156f9c4a0cdbe199d` |
| 404 | opened | Lasna | `0x28538fcc8dc2924b6c28719bd0523f317228ef063cfaeef92c0d37f34a6b4bf5` |
| 404 | requested | Base Sepolia | `0xd5ef2979407c4691a0b11eb3cf8c1246846915875d864a540339f26bbf830ea6` |
| 404 | posted | Base Sepolia | `0x529302d2192af40c29273cfeec2421233cf2cde4dc8ca743516e01c2885dc636` |
| 404 | evaluated | Lasna | `0xbbe2da965f2557491c52c8a0286b60fbc335241803523d96a84918dccfff0a7f` |
| 404 | noTrade | Lasna | `0xbbe2da965f2557491c52c8a0286b60fbc335241803523d96a84918dccfff0a7f` |
| 405 | opened | Lasna | `0x96d936c5c6ed9f20721b6a5dbbb2899fa7ea0e82292aa86a2fb7701ffec1bbca` |
| 405 | requested | Base Sepolia | `0x6bcdbecd99aa2398bee8ff6e8447a2b361cea70a48502974437eb55b65d983a4` |
| 405 | posted | Base Sepolia | `0x606e9b133ffa079128793fbb48677baca34d5ed8e22a03af8a73b829e4f7135c` |
| 405 | evaluated | Lasna | `0x175885d809ccfd99a572877bfbd5c7655e5732b7b2db4b9f008d9103190c1ea7` |
| 405 | noTrade | Lasna | `0x175885d809ccfd99a572877bfbd5c7655e5732b7b2db4b9f008d9103190c1ea7` |
| 406 | opened | Lasna | `0x9919537fe60b0e7463a1eb41e7e8ef3e2bc118e181dd556d3fb3ab96c1b18b78` |
| 406 | requested | Base Sepolia | `0x85c05055cc8271ad9bffd2e227bc82638a0326bd4121e0143c98ec6ed28b67eb` |
| 407 | opened | Lasna | `0x9ae12cbdbaf2eb0e24693d3ebe0b8dd3213c82999c9162ba0e52c704f8a29159` |
| 407 | requested | Base Sepolia | `0xc566abded2c088f80a22ccb924324f0dcb5d7be43b4223c3d02951ab14687c20` |
| 407 | posted | Base Sepolia | `0x23570df89878712c6ab122898313945e0f781e96f085cd05ec04c29131ab9dbd` |
| 407 | evaluated | Lasna | `0x06fe9dad7d68f052c070951870d20847545bd4d8e79f8e6977e5ba9f0da2dbdd` |
| 407 | noTrade | Lasna | `0x06fe9dad7d68f052c070951870d20847545bd4d8e79f8e6977e5ba9f0da2dbdd` |
| 408 | opened | Lasna | `0x791ed703b59b62924da36d51a9200c4bfa8a006f71f1552ca66e4f7e9df8f243` |
| 408 | requested | Base Sepolia | `0xf4649d8d55e6ee7df8934aecc9b942d755ec4ef8ad62133907de14e83ed1cab6` |
| 408 | posted | Base Sepolia | `0xed84fc91d241746521bd2fc8bc56eb349503fb9b7a1eeae06f18ce8dd05af97b` |
| 408 | evaluated | Lasna | `0x97901003d3dcc18957b911c5e06ccd111470a1a8c7df8fa677331f27af5670e8` |
| 408 | noTrade | Lasna | `0x97901003d3dcc18957b911c5e06ccd111470a1a8c7df8fa677331f27af5670e8` |
| 409 | opened | Lasna | `0xe423ad2d0aa146af7fd2109a58bfc4da57f50bef33bc9b73b404a48ba121ab32` |
| 409 | requested | Base Sepolia | `0x1e56f1ac5205f480b3b779bf3dc11d0130a5aeecc67137bd22c7b5074aea0f56` |
| 409 | posted | Base Sepolia | `0x04415face1e78845ed111b237eb4da2d7a6ce1d231086a5ece94bb7fe49cd7a7` |
| 409 | evaluated | Lasna | `0xaff201e9907cac706f755695ef17deafbaf1354ed68adfc0ef5d5d33a89007db` |
| 409 | noTrade | Lasna | `0xaff201e9907cac706f755695ef17deafbaf1354ed68adfc0ef5d5d33a89007db` |
| 410 | opened | Lasna | `0xad69588911980430c275245dacf87a922eef751d940606c974274895efa8ea6c` |
| 410 | requested | Base Sepolia | `0x0f29f4e3990079c7323dbee446fed785a94efc10376a4b1d560c08cf1fc52c7b` |
| 410 | posted | Base Sepolia | `0x43d70c216174df33e1e4e68fc4a25d8d1a90e2ec1bef84f6040ec7dc26f2dd9e` |
| 410 | evaluated | Lasna | `0xb694e2ba68998df079be41474cf7489f4f62e494e38abc38374efca2e75b0122` |
| 410 | noTrade | Lasna | `0xb694e2ba68998df079be41474cf7489f4f62e494e38abc38374efca2e75b0122` |
| 411 | opened | Lasna | `0x223922f7a7775ddc8a54bda65c0bb450b6352d8987684dd2a46345533d0f6069` |
| 411 | requested | Base Sepolia | `0x315a32918f5a177b8b16f761e33e98f1d24bef10b7636d7a9211c29c80e908e9` |
| 411 | posted | Base Sepolia | `0x241d246515545964b696b671b824394f5ab296fcb13872a191e6f74641b7eb88` |
| 411 | evaluated | Lasna | `0x6ef83e4d056b91c1f5e33d6b6789180aa13a8a3d19adf01972f31db281574340` |
| 411 | noTrade | Lasna | `0x6ef83e4d056b91c1f5e33d6b6789180aa13a8a3d19adf01972f31db281574340` |
| 412 | opened | Lasna | `0xc81ecdff1b1217cd042ccd622fb9aed136719d5625bd47c77e7fb1899441c123` |
| 412 | requested | Base Sepolia | `0x2920ce50f97bfd4a308c3a94f7fb425da058b01d8367c45c272d15018762693e` |
| 412 | posted | Base Sepolia | `0x44c2f6f1df53a1a0f5e6ce7a6ddc5c6a341e3cbb38de289e25b458dd8b3e292e` |
| 412 | evaluated | Lasna | `0x21dd996138b8c19b88a1a0e31413f9fbecdbe76e8a25f84b47b1df87c88341fe` |
| 412 | rebalanceRequested | Lasna | `0x21dd996138b8c19b88a1a0e31413f9fbecdbe76e8a25f84b47b1df87c88341fe` |
| 412 | rebalanced | Base Sepolia | `0xd6b3d562c00889ec0500c030cf55ea8e906e659f45cad17faca220e725682781` |
| 413 | opened | Lasna | `0xda3987b80bf1175584cfbca74aa157ddde8dfd2cc2b10e5caef96efbf15d6e60` |
| 413 | requested | Base Sepolia | `0x2affe72b581297bbbf1a3ecf7878e462bac0813a446c2838dcda7d24df7bbd6b` |
| 414 | opened | Lasna | `0x20a586d4e60d58c699aa0bd91ef60ab00bbbff029bd7025471fbdb7d4ddd2999` |
| 414 | requested | Base Sepolia | `0x18b0aa8b85d7fd068075e7147a01084bd889e6926c64132a7a86548c843effb8` |
| 415 | opened | Lasna | `0x3cfdb38bd7d287f4450bfac257d3419be147aa597edda4d8a711c18d0357495a` |
| 415 | requested | Base Sepolia | `0x434d29d797853e377c76757637c359fc1134e7b49e290ec28b80141ec5520085` |
| 416 | opened | Lasna | `0x5d21d8d794247ee4cc4c3bc8f798fd8c6394d147d7a083d9775497bc4dd1a938` |
| 416 | requested | Base Sepolia | `0x77f1c47db9893b38a6db8ec3a05ae1490c179bb8578c7381760734b7b7cdb7e8` |
| 417 | opened | Lasna | `0x25db56e45f25f53252563a3ee54a465261aef84c68e786da125695db7036123e` |
| 417 | requested | Base Sepolia | `0xe681581dda05b6d7028654b36b8f6127d6d0507848be5b8e3da19ca8f56ebdaa` |
| 417 | posted | Base Sepolia | `0x6c7171cde3a289c63cd8c13f983eaf7f571d9859ea63512cdc89210118412bc0` |
| 417 | evaluated | Lasna | `0x78120c7b9d20a675362144534e1493d4e54fa11ae1b2b6c0807fbd39d695c818` |
| 417 | noTrade | Lasna | `0x78120c7b9d20a675362144534e1493d4e54fa11ae1b2b6c0807fbd39d695c818` |
| 418 | opened | Lasna | `0xc10f25b1ee74eb7530e3c8319dcd348f1c3620851a708a06b9bcded43f852334` |
| 418 | requested | Base Sepolia | `0xd131d188672e9ccc503134a142265a5aa430ec6f58410196eedb951e935951c6` |
| 418 | posted | Base Sepolia | `0xae83607ab3fcd05174d98a089cb1ed476228e1d53df695791f4315b7b43cafcb` |
| 418 | evaluated | Lasna | `0xe0864c626adbe730266f880229e74099b291ef9a59e790622bfae203fb3323da` |
| 418 | noTrade | Lasna | `0xe0864c626adbe730266f880229e74099b291ef9a59e790622bfae203fb3323da` |
| 419 | opened | Lasna | `0x0f1ca305a383a0238d09ecb47263db2ae630598b74e14048e7a6a2127fd6c2d1` |
| 419 | requested | Base Sepolia | `0x13d0ffd7e28de06ad667fb3d48cba717e9ec02ad625d6939c64b2b3c6b7bf0f0` |
| 419 | posted | Base Sepolia | `0x4250fc506c78dfda335709a92afef41802e58797f980a337856f989a798c78b3` |
| 419 | evaluated | Lasna | `0x598c28d60443c9a84f1215b891b598d8d51348c106f88794bdd0ccb050c257cd` |
| 419 | rebalanceRequested | Lasna | `0x598c28d60443c9a84f1215b891b598d8d51348c106f88794bdd0ccb050c257cd` |
| 419 | rebalanced | Base Sepolia | `0x3e7b665708d5342a057cff21c2796555cc4b639a2743a403fd59a9786576fc3d` |
| 420 | opened | Lasna | `0xbb9745b068119c95c6fe9fdc1d35fdf206c3fb92d3b736df64a0dd57e2648137` |
| 420 | requested | Base Sepolia | `0xf5738c9cd2f1db9d88b0ff781b303f39134dc0d5bdeead32395f066bf23277e3` |
| 420 | posted | Base Sepolia | `0xb013bac92dafa72715b6189e175f35d80291faba723e9c25e72a5521364e6ca2` |
| 420 | evaluated | Lasna | `0xa19095d5dff828e7cffc666462655c42a3b9ee0c45714bb3936b61e5500cb5c7` |
| 420 | noTrade | Lasna | `0xa19095d5dff828e7cffc666462655c42a3b9ee0c45714bb3936b61e5500cb5c7` |
| 421 | opened | Lasna | `0xb281fbd5080fd9e522375c0d781c7c807ef922152c1ad81451768b18aaaaf6e6` |
| 421 | requested | Base Sepolia | `0x16871655021a539c679a11fabc72ef0ef9b62c7312ffa7ac43d36e790c9db18a` |
| 421 | posted | Base Sepolia | `0x28b417bf2471b2f945c353488b18de1150bef488f65a2cef9e86385b93720ed8` |
| 421 | evaluated | Lasna | `0xa27a42604db293c12b1bb148aa2c351061f29a770d9142dcad13357bb1b9c108` |
| 421 | noTrade | Lasna | `0xa27a42604db293c12b1bb148aa2c351061f29a770d9142dcad13357bb1b9c108` |
| 422 | opened | Lasna | `0xe8a223a3495cae0bad0b73bf80191be0f8713bd6d3a905261d8dd39cef814716` |
| 422 | requested | Base Sepolia | `0x25c94ceb479ffefda04421aed1f557ed13de410b41d3c7e1e649ac33a042fde2` |
| 422 | posted | Base Sepolia | `0x16514a167e0d64259dcb017c56bf6c23b18395cd0476667ee77ebe745d2f5075` |
| 422 | evaluated | Lasna | `0x2dfec19f83f925400b9aeaf571b5aad6c6714ba1701fa9dcdf7853901d446018` |
| 422 | noTrade | Lasna | `0x2dfec19f83f925400b9aeaf571b5aad6c6714ba1701fa9dcdf7853901d446018` |
| 423 | opened | Lasna | `0xf2f5489feaa8b6f23636d075d6868ef4b161233f925311fbd416e2b572390354` |
| 423 | requested | Base Sepolia | `0x70c0447247f8e9164c26bed9bc68371f31cf2d51ff91970f610b942fbff9faac` |
| 423 | posted | Base Sepolia | `0x1dfb072cd306ef02089cc9893eb82d7a0b096384a7b250e3bc105b3b3734d753` |
| 423 | evaluated | Lasna | `0xf24696dd380af723f6223d5225c11035b56e3146b301321d5534eec700edb8e4` |
| 423 | noTrade | Lasna | `0xf24696dd380af723f6223d5225c11035b56e3146b301321d5534eec700edb8e4` |
| 424 | opened | Lasna | `0x0ef977927b9125414ad3866b9ab3dd6231755ada43d95f7c652a096b600bb960` |
| 424 | requested | Base Sepolia | `0x7b7ed01a84f41f53abe3295da806dbea37252be1b40f10369a1f13b1f4d73824` |
| 424 | posted | Base Sepolia | `0x6f1884d6598fc1003fafb8c901e07d11021aa4468be16481cd0336792fa8bdd0` |
| 424 | evaluated | Lasna | `0xea0f9c989ad54d437f703ac677ccbc5ffa5ed08c5d264906e39a3e0403c0002f` |
| 424 | noTrade | Lasna | `0xea0f9c989ad54d437f703ac677ccbc5ffa5ed08c5d264906e39a3e0403c0002f` |
| 425 | opened | Lasna | `0x32ed8b221a0844b4fad39133dea5d294bda99c45ae074ed2f5937b236156419c` |
| 425 | requested | Base Sepolia | `0x3cd572d5cb4080e9e53a108951467ec7c7ccf2f07889bca0061297788f0d8118` |
| 425 | posted | Base Sepolia | `0xb48c53cf7439be94b07db27661b5775f4652ee6e1d5de3103d2bcf067e724646` |
| 425 | evaluated | Lasna | `0xa46248d50dc9f412426e4e255850997df0bf0418eb6baf47f7d86f18b6678a63` |
| 425 | noTrade | Lasna | `0xa46248d50dc9f412426e4e255850997df0bf0418eb6baf47f7d86f18b6678a63` |
| 426 | opened | Lasna | `0xb65c7b20f0885bd6b3a54e770e09780142c4288594e9939690bde6acd7e64491` |
| 426 | requested | Base Sepolia | `0x3a8023f3656c076ef3df0fae3d2c6007aa68cddb4c60ab6bb4bd040f2b8a2361` |
| 426 | posted | Base Sepolia | `0x23f10942631a9fdb3a7a04b8c0709a7d01ab3e7bddb784d73e8e2bd578e29345` |
| 426 | evaluated | Lasna | `0x14f1eeb7a8c61acb49eaecc642d1a50a04a19ae21b29f8b9bc35b548f492bcb2` |
| 426 | noTrade | Lasna | `0x14f1eeb7a8c61acb49eaecc642d1a50a04a19ae21b29f8b9bc35b548f492bcb2` |
| 427 | opened | Lasna | `0x3a7a6ef59c8f1d37636f048ce2334b36ebc3a77240db5e10eb63ac67c7889a35` |
| 427 | requested | Base Sepolia | `0x42effe7748aaa2aeac5c93c7d02d271f4c2d90d5c8028bf8ef8db5b1663a61f1` |
| 427 | posted | Base Sepolia | `0xbbc5e8a61360f840a17f6f71c198fd0403b0fb6f560e6e4103bd87d079b1a6a7` |
| 427 | evaluated | Lasna | `0x064d046451745062300488fec63d50f37c17476b5f2a6504cd796733b4b0949a` |
| 427 | noTrade | Lasna | `0x064d046451745062300488fec63d50f37c17476b5f2a6504cd796733b4b0949a` |
| 428 | opened | Lasna | `0x27a627f056f225838b8f1c80b386a9be182480af83ac098eec091b8279a30a86` |
| 428 | requested | Base Sepolia | `0xcee6dea2ae39372dd13bbec058d4e891526492bf600f66caf01ecb6d2783ab94` |
| 428 | posted | Base Sepolia | `0xdda61bb1033c7fb968a659bc9666a3f84fc245fa8ebc000262fbde31b50d616d` |
| 428 | evaluated | Lasna | `0x417178e7861aa22e0894bf28dc05fbfd1c59cd86d9362e177756c7a63efce346` |
| 428 | noTrade | Lasna | `0x417178e7861aa22e0894bf28dc05fbfd1c59cd86d9362e177756c7a63efce346` |
| 429 | opened | Lasna | `0xcddbea4333d86526812e0be434ccc26eb3ae0254227d751112f733e5f57ad2e3` |
| 429 | requested | Base Sepolia | `0x1bbfbad5b810a8d24e108784e49eff30a93d8dc0aaf541c7fccb249f2c4dcf0a` |
| 429 | posted | Base Sepolia | `0x759e0ad3625eed838ea8bbb319607df28c2a78eebd947299a672fd36144626c9` |
| 429 | evaluated | Lasna | `0xd6f27af00ecd6cf64d1a41141bfcb79628806ac9de50a5fa3cc0908c19d7ec88` |
| 429 | noTrade | Lasna | `0xd6f27af00ecd6cf64d1a41141bfcb79628806ac9de50a5fa3cc0908c19d7ec88` |
| 430 | opened | Lasna | `0x9887acfe33512e70dfc1ab0427bdd24205dc4f695a2301aa14bc19c60391f9a2` |
| 430 | requested | Base Sepolia | `0x53029fa10a26bf734baf627fd2bb8c5c6e1df32dcab73c04f89a06040b4795ce` |
| 430 | posted | Base Sepolia | `0x8750979046a580564e226f9a1a6d93f90e6f66c5b1db66af33f6ebea3c7df246` |
| 430 | evaluated | Lasna | `0x4f95f5d4014976168dca171666935ea09be56108d068f9bcec35b13f7b748a1c` |
| 430 | noTrade | Lasna | `0x4f95f5d4014976168dca171666935ea09be56108d068f9bcec35b13f7b748a1c` |
| 431 | opened | Lasna | `0x4ce30cf9ebc324ac2399460e18ed99e9d7095dafaf1ad08333bf5bda31466c60` |
| 431 | requested | Base Sepolia | `0x67d58a9c8c0d60b229f4c9adfd61cf50ccce8261ad643ef0ed62c9370d36fc71` |
| 431 | posted | Base Sepolia | `0x594eb35a5f2f3d24008e2a97b59da32581590064f8ce531f4a7cc34eabdf87c2` |
| 431 | evaluated | Lasna | `0xe1eb08d5cac60676b7157b40a06bddcfb8f0cc4f317f85efcbc2f222096dc8c8` |
| 431 | noTrade | Lasna | `0xe1eb08d5cac60676b7157b40a06bddcfb8f0cc4f317f85efcbc2f222096dc8c8` |
| 432 | opened | Lasna | `0x2ae9c9813617b66adc44931b67867633a328479061d1933d58bb5f0371b62f61` |
| 432 | requested | Base Sepolia | `0x1d40deeefe026f8c8301cb40f5a9b9dcdc4cb64195ebd1aac6b920f1a0b6abb3` |
| 432 | posted | Base Sepolia | `0x2a16585bd80d8875751a5151366bb61c0364cd8bf8d6cfe30951192b523a62df` |
| 432 | evaluated | Lasna | `0xa7853ad757a7a530b71e024c82a8ac5b52bcd42a7a2838d4fd06835a28175802` |
| 432 | noTrade | Lasna | `0xa7853ad757a7a530b71e024c82a8ac5b52bcd42a7a2838d4fd06835a28175802` |
| 433 | opened | Lasna | `0x81a03a6ccd36089bee33572a745f27451d3fb71f82fa676fd61f4804220e5474` |
| 433 | requested | Base Sepolia | `0xf9233c9502123c23916b45354c945817c55aa05fb8e187633846ab92c40b34c5` |
| 433 | posted | Base Sepolia | `0x02d73f0d85003d50a81f3053acb2115bc3f2cfb2381e0e4130c07c0cbc77d283` |
| 433 | evaluated | Lasna | `0xec577fd25e7637590e20ba05722b725f2b671272c25da79bf177eae49f6f8a16` |
| 433 | noTrade | Lasna | `0xec577fd25e7637590e20ba05722b725f2b671272c25da79bf177eae49f6f8a16` |
| 434 | opened | Lasna | `0x788c0791552eefdbe6c97eec9dc8c2d790017ca3e046b6345385e30009275f91` |
| 434 | requested | Base Sepolia | `0xa7202e81ea3b7a9b803d7dafc3af2f91395f09f30111ef4f3935f766508c2cd0` |
| 434 | posted | Base Sepolia | `0x83ed46cf3e70ca79524f574de4425bea10e67688aab2ec2bbc2f90b9cc6f4706` |
| 434 | evaluated | Lasna | `0x2c171cf5d017033073383891ef996b2dd377e553dc16edb6c68bac62db17f0b6` |
| 434 | noTrade | Lasna | `0x2c171cf5d017033073383891ef996b2dd377e553dc16edb6c68bac62db17f0b6` |
| 435 | opened | Lasna | `0xba22dae5c79edff70f72d4644c153eab5a64bdc018bd33490a029f331909bc93` |
| 435 | requested | Base Sepolia | `0xac7605fb7c46097443a34d9c4a1ec86570a7248c084ec21142928225ca88dcbd` |
| 435 | posted | Base Sepolia | `0xa754a5e0a8df0781a7fce52450b2d000a061e95c34de0194ca1ad45398035282` |
| 435 | evaluated | Lasna | `0x58b1b7899961442d705bde45e2fb95b68d4fd505aca413561cd1a2088f5bd6db` |
| 435 | noTrade | Lasna | `0x58b1b7899961442d705bde45e2fb95b68d4fd505aca413561cd1a2088f5bd6db` |
| 436 | opened | Lasna | `0x3d0d9acbc3044ba2b72bfb0390c010fdabcc1131eaf7311bf32aec0082c6d807` |
| 436 | requested | Base Sepolia | `0x00613436df67cbdf9832705b035f6ca37ce20f1ce23057a16d74f566851133f3` |
| 436 | posted | Base Sepolia | `0x1767daeee31b55c1f47991106079465e5332e7a7c9b98b49002ef324c5cf6d28` |
| 436 | evaluated | Lasna | `0x4b16dc947af8190575b93eeaf9628ea3f50f316a0612d3d80cb4c21ae267474b` |
| 436 | noTrade | Lasna | `0x4b16dc947af8190575b93eeaf9628ea3f50f316a0612d3d80cb4c21ae267474b` |
| 437 | opened | Lasna | `0x1a469cb65811a5b8a5ee86568bacb2a951f34bb1157ef0bc62f976a0c5174f67` |
| 437 | requested | Base Sepolia | `0x6eab1eed19888c58276edc2bf3a2df70fbe1029a955abd7e16a73e6a00fc94f3` |
| 437 | posted | Base Sepolia | `0xa4d3217b5f350a86c6e58d8daf2bccec14a8054f16585bcc740b9f1b14007911` |
| 437 | evaluated | Lasna | `0xa0b5c5e17bef97d210510f8e896a828628b04a788cb4585ec742bd3e97033584` |
| 437 | noTrade | Lasna | `0xa0b5c5e17bef97d210510f8e896a828628b04a788cb4585ec742bd3e97033584` |
| 438 | opened | Lasna | `0xd99f2cd1f16d833422123380ee263205de02ede028eea08dcad0ac0ed5ddcfff` |
| 438 | requested | Base Sepolia | `0x1feecbe57ccc9deae8193efac383078f01ef039c4cf36f50bc9a87d195166c2f` |
| 438 | posted | Base Sepolia | `0x28f215de9caf900d0f2876ff0c8fbbddef90a25d6d652e9452def2e6f1ce21ab` |
| 438 | evaluated | Lasna | `0xb68d641570d027c7d41b763f0754348591f68f074938867b16c918044b3a348e` |
| 438 | noTrade | Lasna | `0xb68d641570d027c7d41b763f0754348591f68f074938867b16c918044b3a348e` |
| 439 | opened | Lasna | `0xbbedb57813ee6c95a1dd9bdc38e2f7c794332eddee6eab0e33110f025d13cdcd` |
| 439 | requested | Base Sepolia | `0x9b9ab599fd7aed9d78556637e3364d8be39e1d318e0e6c52eface1760bb2e266` |
| 439 | posted | Base Sepolia | `0xb526a9886fb6deec1293b54ae3cd0ac50f79bae104cd1161c6818f09ae65d499` |
| 439 | evaluated | Lasna | `0x492aaf892a1bb8ec4073b56cf9a943ea1fbe5b9fb47de380b57f72d65eb4aac7` |
| 439 | noTrade | Lasna | `0x492aaf892a1bb8ec4073b56cf9a943ea1fbe5b9fb47de380b57f72d65eb4aac7` |
| 440 | opened | Lasna | `0x9edba8033fdedc1f52ba6729dc91785d2f1d8aeef28e2ff452c6dbc4558ba5d3` |
| 440 | requested | Base Sepolia | `0x471d5ef6cf4158e980b08d7d3c3ce0a4ccf89e7a9a9b9babb576e4b4b623706a` |
| 440 | posted | Base Sepolia | `0x8cae205c2795201cda880d57eb8af37a040d2f62c57aad891c1efe9d5353da73` |
| 440 | evaluated | Lasna | `0x3ced8b746a32e13f3c032d206b60e387fde1680e1260277023df417a8d6d3603` |
| 440 | noTrade | Lasna | `0x3ced8b746a32e13f3c032d206b60e387fde1680e1260277023df417a8d6d3603` |
| 441 | opened | Lasna | `0xe69301061de54917b598296f24c5b2400786e5130ccc04b942ba6e98c8e010bb` |
| 441 | requested | Base Sepolia | `0x757c36c19770dc9a18afe0d0c81d3b432765384d20d3430c28ff55d92ab2b99d` |
| 441 | posted | Base Sepolia | `0x857c085f661eb7e6b467c98005d564f05c914769d91c6ade8ee20d6420e9b792` |
| 441 | evaluated | Lasna | `0xbfe53f42f8841d15ddf990128dafdd690eb89c0235285d4b0f3691af52c5caa1` |
| 441 | noTrade | Lasna | `0xbfe53f42f8841d15ddf990128dafdd690eb89c0235285d4b0f3691af52c5caa1` |
| 442 | opened | Lasna | `0x7af7a893f5252dd4433893fd635b59a93c4622de116a2b539c59fe73860d49e5` |
| 442 | requested | Base Sepolia | `0xf14edf88ad769b251b31e87cca8beee4e4833dea7e2ba51514f01426b095651a` |
| 442 | posted | Base Sepolia | `0x44f5374e601f7fc82c20e652d28df9d7c581da6d23c1c14cd1fb8c047487768c` |
| 442 | evaluated | Lasna | `0x03cd150ee6bfd6a0cd1c75459210f55ef6b2f1d8cd1939b8326f02b287fb6b4e` |
| 442 | noTrade | Lasna | `0x03cd150ee6bfd6a0cd1c75459210f55ef6b2f1d8cd1939b8326f02b287fb6b4e` |
| 443 | opened | Lasna | `0xed1cb2d08b885df319531df000272b7c585ee5e9289a7ca11bbc3082e6762a90` |
| 443 | requested | Base Sepolia | `0xc07ec48b958d60ff9d6ddb61aa61ecc712c78344a9c60f04771227c127d583e2` |
| 443 | posted | Base Sepolia | `0x25fcb9985622422b06895605aaee674f2a72b05ec50fbb6cad0976e7a7a0277d` |
| 443 | evaluated | Lasna | `0x6d859b3c196221c91e5b7287dc026e922e2c1404e059d5ef71daa9e69e30a95f` |
| 443 | noTrade | Lasna | `0x6d859b3c196221c91e5b7287dc026e922e2c1404e059d5ef71daa9e69e30a95f` |
| 444 | opened | Lasna | `0xbf0d88248b061ae8c2b163bcee55feef29b3e58f2a7d5171b06a586406207c0d` |
| 444 | requested | Base Sepolia | `0xe9113ccdbdc591699b99286d8794e874a5d27cb4ab869f6cc7773c2d7b9f1657` |
| 444 | posted | Base Sepolia | `0x903d44f5f790246ecfbeaa1af7c7337ced0eeb958d150df20c959f5746c77edf` |
| 444 | evaluated | Lasna | `0xdb670eaa5802d6ed7373c566046ccb8d87cac05b0c90668bcb4b1e6a0dc2bdf5` |
| 444 | noTrade | Lasna | `0xdb670eaa5802d6ed7373c566046ccb8d87cac05b0c90668bcb4b1e6a0dc2bdf5` |
| 445 | opened | Lasna | `0xee23746a6a405823891b51d78bfda17b1e8cd67958cc821c57597df10439f5a8` |
| 445 | requested | Base Sepolia | `0x4ecb19c4b8cf95cde380cc1f844ffd5a866493c87d6f082558c09a8329ba025f` |
| 445 | posted | Base Sepolia | `0xfa869a0bd6c3c362009ac70edeadf3329103d323ba8d46841c9da555ab906ce1` |
| 445 | evaluated | Lasna | `0x63190bbef16af6be978656b703ebf2d85571e11036b1ab9c9ea6c64d76644bd8` |
| 445 | noTrade | Lasna | `0x63190bbef16af6be978656b703ebf2d85571e11036b1ab9c9ea6c64d76644bd8` |
| 446 | opened | Lasna | `0xc8f05578a4679ae758165d5ee6a72a24390c750079cbfc227c99186a27f4f76f` |
| 446 | requested | Base Sepolia | `0xd5bf1bcd03f5592c79648795d84d160180006b99cff356f1d0bf5b3cb2fc1eac` |
| 446 | posted | Base Sepolia | `0xd7ea0c49b35c066fb51160b831ba642cccee1742f3dcb64b0bd53c6b251b0448` |
| 446 | evaluated | Lasna | `0x91e658d6ff6c2a8364eeab3d1012fbb7c8da04001d9a59a95a7a24a8cd777280` |
| 446 | noTrade | Lasna | `0x91e658d6ff6c2a8364eeab3d1012fbb7c8da04001d9a59a95a7a24a8cd777280` |
| 447 | opened | Lasna | `0x7324a86dca24f6d55d405d72842b415379f969702efb2ae50df4325418463b89` |
| 447 | requested | Base Sepolia | `0xf564e96ba9262da3f45bc7c18686c9f3362af2946d5a837152a3bf3dab9fbd12` |
| 447 | posted | Base Sepolia | `0x433111bb161a99605227a0d2a54ab60ad89cbfa9105dbfc9c8ef6a31356b8a5b` |
| 447 | evaluated | Lasna | `0xd6c723a5dbf24f511179bf0d3fcb8169c56223109bc8d267cb38f13a3f9d55fe` |
| 447 | noTrade | Lasna | `0xd6c723a5dbf24f511179bf0d3fcb8169c56223109bc8d267cb38f13a3f9d55fe` |
| 448 | opened | Lasna | `0xabe818ac23210bf39d24ef17595df1cc299c27027f24cd03afd72dc5e8f4d83e` |
| 448 | requested | Base Sepolia | `0xd204b6fef7621126928103b2a44997f7872426326a5145e9903f29d40637d9b5` |
| 448 | posted | Base Sepolia | `0xd90d19e5877e7d4e11c252928b4d6d6ffb229463655a62e8eae2f66ffeaa4328` |
| 448 | evaluated | Lasna | `0x653e08b160258e6999deececc93c71c56b4b0b4ad1400cdb9089e00fa3634e16` |
| 448 | noTrade | Lasna | `0x653e08b160258e6999deececc93c71c56b4b0b4ad1400cdb9089e00fa3634e16` |
| 449 | opened | Lasna | `0x3f0664b8f1ce7c3af8cc73f060a04df87055fa94315b80a507c2a2343a05ab71` |
| 449 | requested | Base Sepolia | `0x851915614c80a481bc93ca5c3ce8d17ef3e5576075231b46747620db3ae5b6cd` |
| 449 | posted | Base Sepolia | `0x37379292a46429f3428404ed6bac287136329867854ee03043d71f847fc9c5d7` |
| 449 | evaluated | Lasna | `0xb8732ef0f65e08cc61e876e3974e020867920d7eb8d9e3dd860967fa59eb830e` |
| 449 | noTrade | Lasna | `0xb8732ef0f65e08cc61e876e3974e020867920d7eb8d9e3dd860967fa59eb830e` |
| 450 | opened | Lasna | `0x7e774459de17472a9eb230a18fbfa76bea6333d2ed2679dab55ac1fc52b32b98` |
| 450 | requested | Base Sepolia | `0x673315240aa6153b57bbb393fe754d5e235107d3dfb24a68936f9760b981bf18` |
| 451 | opened | Lasna | `0x7fa30e9fe490d9e690c3a8323f790d8d0c718754f3e32c04965b4a1fe95847b2` |
| 451 | requested | Base Sepolia | `0xa13eab7076c028963572bc50833b1d1bab0f532b0f13c0c881a8fb9318e67ad3` |
| 452 | opened | Lasna | `0x63970b41581da39faee0cd00c0f40068925fe1760250033c543e34bf783386e9` |
| 452 | requested | Base Sepolia | `0x61155a71d9b765eb22bfc4d51a7d7acef3fd15ced3f1793151eb8d431e06d8ff` |
| 453 | opened | Lasna | `0x146927824df75631676849d35aab4e820beb919bb4dd894a56934f4550e8f6bf` |
| 453 | requested | Base Sepolia | `0x091910552212bcf8658dda585752ca544d2dd3910f2b89be986ddaace118b381` |
| 454 | opened | Lasna | `0x675c11a3448072278d18845430b90498e1821f5a1310506ff9ae8525c3450bb7` |
| 454 | requested | Base Sepolia | `0xcb17c41cbf0f360eb4471ee0ed066d134f1a779fed71ed8488106bc90bb70acb` |
| 455 | opened | Lasna | `0x2b1893538e5d40b6a3adaef47a0b86eb61e3042595941add9cff80924392b8f9` |
| 455 | requested | Base Sepolia | `0xc850f09084fa88aa25124a5a037c083d954e7fe90232cb4e63775ace9acb1783` |
| 456 | opened | Lasna | `0xec00243ae7ddd25d87dd7a1b7dee5aab7c9be00de5a792707e0aa92a4a444326` |
| 456 | requested | Base Sepolia | `0x842dffcdf0cd367932ea13d85801e0b8ab7289e500db6b61abbcc70cb83031b8` |
| 457 | opened | Lasna | `0x4328445e1c567955f1efcae41b458f88e0ed6dfac28e41881f8b0b7921802c73` |
| 457 | requested | Base Sepolia | `0x0ee78f316801439fe24869dd09955f18df3ea91d0eee87871fa85f9d2c7bb068` |
| 458 | opened | Lasna | `0x441caa1c2ccdacd1b8634503fc05ea1c616c8d2cd2875727ccf29e9496a3369b` |
| 458 | requested | Base Sepolia | `0x7ebf5ba017d207fc61b11a28864487b8ae9b567b467e4b4053f214c0c389681a` |
| 459 | opened | Lasna | `0x2a310a7caa0df52755ee31dc63a3a0191018feaadccbcf1cc0c9d63b15186ce9` |
| 459 | requested | Base Sepolia | `0x72e4fb024c059959fd0e96056aa42f395845291b19f3b3b560563a9c916c3379` |
| 460 | opened | Lasna | `0xde391b22665dd7fd0fef26ab9f1f8ac97b72f9d6ae86431ba67ab88d78325d47` |
| 460 | requested | Base Sepolia | `0xc66cb761cd2eee835562a96f6fa3bd6b3fc739b04126a1386b3dfefc91c7e577` |
| 461 | opened | Lasna | `0x15c915ae02d678595e82a98b826451dea10db1dd26906c4c94ac120b8001dd8c` |
| 461 | requested | Base Sepolia | `0x8d2f7908728a713e1ad759f7f693de6ea9bc5d41f9a3c11ea50834f58bb7f25d` |
| 462 | opened | Lasna | `0x62eb363496417bca78061915a370c85cad1306b234c1fcd780401ac84d7f76fa` |
| 462 | requested | Base Sepolia | `0x31a96cccdec96ff9f5a925994fc5d9ef2cb30577a0168b5abb8c1c22779eff33` |
| 463 | opened | Lasna | `0xd6f901596bdde83cb05e86c7dfd88b3baecd5e5a79bee02d0e6954e00e8869b7` |
| 463 | requested | Base Sepolia | `0x9a78deb6f305957b941be64265c6f86fcd6c7ac7a38bf33a76f8acd8041b9ede` |
| 464 | opened | Lasna | `0xee2ba53831ace3dc42bb7453ac2dff4bab3c0f18f4be94fb76c968f51be2ae3b` |
| 464 | requested | Base Sepolia | `0x45e65da49c9e7ba93050e9d3860a0e5c18bdbccd689d0823a9f3709a20e9c8ac` |
| 465 | opened | Lasna | `0x8d810bd3bf0dcc5b7507f5c76a02d5ab391b37380295327ff5c8ce3221d8e04e` |
| 465 | requested | Base Sepolia | `0x5957f034e06f48d2b98e52c375c92cc879f9e472eb81c0b099b3ac1d14cff4d3` |
| 466 | opened | Lasna | `0x5d2e9dd4cb2135705aab56e73f5a9a7d52d984089814b75d361fda033d8cd68c` |
| 466 | requested | Base Sepolia | `0x895b4c103c3ec9e9e4a591ae756d9c872d9207ec39735ad4fd919d3ebc5fbe56` |
| 467 | opened | Lasna | `0xb490220bd96dffb186c2b2a2ccc953210ed0ad9ccd0a3df07bfa2ab0fb7cc7b5` |
| 467 | requested | Base Sepolia | `0xe4b49a2db64c7233a31a709477d764d9b79f019a246cba25e0fde5026d89d177` |
| 468 | opened | Lasna | `0xe1f9c4c210320c30c75220bc13d384cc23767dcd4b5005221c705ba13938795e` |
| 468 | requested | Base Sepolia | `0x28a47de8c49b75d1b688d25f0379b83459a5a5c5125981ed62164e894814d7dd` |
| 469 | opened | Lasna | `0xac32c0cd8997a55260d66289eb676ebe232a1e5bd1653e2f184211ffc14fa9b2` |
| 469 | requested | Base Sepolia | `0xc38527b6f65c3949141492bc7d7bc9b56ba1cd03f45e9fb293701ed314718f12` |
| 470 | opened | Lasna | `0x877dce94d98a0f15b0ebc6ee46ab66bc3b00a06711c33dcbc0f1636eed6b6140` |
| 470 | requested | Base Sepolia | `0x8e1238310e552d5dfa1c674e3bad18dfadbed74e0bf55b8747a2df923dcf7c88` |
| 471 | opened | Lasna | `0x275fbe6cbb64de526975b289abd6ba03dd490064e1f2f7559fbc6b40cb445fe5` |
| 471 | requested | Base Sepolia | `0xb2cf91d809b86e1ecbc1e48e5476ddff71cd016da785b79b8886532ae9808e52` |
| 472 | opened | Lasna | `0x364f12d1757954e8bbef95c2115f1ed1d8097ac503f2bf4e04b7894c54011898` |
| 472 | requested | Base Sepolia | `0xb833f59ee493a45eab583972bd385c522897f2d733e8527224f2b604cdcd2c3f` |
| 473 | opened | Lasna | `0xbe4e73348fbec593c103c5bea2c6d5ece6a34ed647c467b12aba7c1fb1d49172` |
| 473 | requested | Base Sepolia | `0xe45044f64082084f68c190062ceaeba0736917cb447186dd1dd6d620fd1d57de` |
| 474 | opened | Lasna | `0xcb95da63e05e92a3e558b4ad3c22ad71fb1b547db66847e569845c241d9b650f` |
| 474 | requested | Base Sepolia | `0x5b3a7000f233bbd4ab54a956862ad4c12e6afd7450d5ac6d543d7a6325424d0e` |
| 475 | opened | Lasna | `0x245a682f6dcec47e3b6a6cb77494f27a4014c840d2d1c96c0cd94e161991a102` |
| 475 | requested | Base Sepolia | `0x6b719b17e4942f060a8b10fd3f2e4547cc995fb811e41e46068e46b93445250c` |
| 476 | opened | Lasna | `0x951f75f56dd0d2fec8e10004badff8a0c6dace78cf2f6ce87fbf41070f307b29` |
| 476 | requested | Base Sepolia | `0x2cff6d8cac1eea0655051217de7b9f5fbb105b1362bab312d8941f0decf09888` |
| 477 | opened | Lasna | `0x320480bb312faea764fa34121165f7667fa960b20a41914b735d45db8f878b6d` |
| 477 | requested | Base Sepolia | `0xef638e4a52f2f7717c98eb3d626bc46744f4f4db3f7eaa61b584dd1b577b6656` |
| 478 | opened | Lasna | `0x61bbe51f93fc24b73f894cdcf733e04de027bc4a1750f58bf9172da2dde0a728` |
| 478 | requested | Base Sepolia | `0x7791b6e9bea0655a928e720cc6355642b5e2f1b4b50edec82cc92d45bff852d0` |
| 479 | opened | Lasna | `0xf56c47715f7fd1ee2d501abce77f961d11866b125cae87426c26d0e4289f6d22` |
| 479 | requested | Base Sepolia | `0xe78be09c5c0f7cc3db2d512f89e3d2c3d7cbccbf1272fb8b0d2bfaf69b85f045` |
| 480 | opened | Lasna | `0xcfeae9e1a6b450ee8955878830168e7948954eb8e6f048f4a910e4b3d1663ec3` |
| 480 | requested | Base Sepolia | `0xdfb4f853d3217cb0ee669e0a6152eff3f62e83bde0112ff921bdd6828446c719` |
| 481 | opened | Lasna | `0x3fcc29b7e25835abbc7e81e8c7afefecff7d69de5efa978fa18717c04495f054` |
| 481 | requested | Base Sepolia | `0x70d17f253eef56295cf7c3b01079df6998d8e85ee28ee1866b1ba35483ec735a` |
| 482 | opened | Lasna | `0x0f054316a13a2a4046ebca0a5ac522e5fd606d77e5851c4f2de3c26cbaf4600a` |
| 482 | requested | Base Sepolia | `0xcd7974285370098ff84696506167cfc6c8e2d77507c158387c0017dda05e3d74` |
| 483 | opened | Lasna | `0xbd4f4d6dcdaee3bd949cf74481bc5a9b9215acefc21e69fae87b96388bf7c7ac` |
| 483 | requested | Base Sepolia | `0xca24a97fed80a1407367aa40f2004e9b8c29716983a596817f4d0fb29005c246` |
| 484 | opened | Lasna | `0x0a646a9368d1dbb900adda7c0a2e10dc2de8404cbeb5a7e204936b29371b15b4` |
| 484 | requested | Base Sepolia | `0x90d5f504e155566b14f05c7cf4542ac1123b2dd6661265bed53f9fdbd0c2afb1` |
| 485 | opened | Lasna | `0x98d13fac612c1d67d5bad68fc5973c6ee4d71031f89106d9059473601fc60c6c` |
| 485 | requested | Base Sepolia | `0x4effdcf74bd3d8686673e92eb518822746ecb964a9a104241f4583bd191b798c` |
| 486 | opened | Lasna | `0x0b4f0f2f760e26f26ae1c385205589578cf9fc4c32272e5d3df0b2395e943979` |
| 486 | requested | Base Sepolia | `0x175578ca56d1a3ee90ea7c1c5ed84e82ebc4e03e3ef524dfe9e560759bf9b487` |
| 487 | opened | Lasna | `0x2d9b2e231515aec1628fd0cae7fbd37b13b9c0330fc441346e329a1135edb5fd` |
| 487 | requested | Base Sepolia | `0x48281f2084587087abf72824e084569164400a1e64caacfce6fc036224f423f4` |
| 488 | opened | Lasna | `0xa7a782b417125a8f186fa8e424f5de9f964612544ce62b0af536277de242ff86` |
| 488 | requested | Base Sepolia | `0xaae0bb5110f712f57d1574baa77d65ca2eef21f2b95c2959ed66d459c2a981f3` |
| 489 | opened | Lasna | `0x6540200630ba7ad61de337dd33760dae65e644d202d47d7b9e0ca309ff616d69` |
| 489 | requested | Base Sepolia | `0x5d134fee1d82c3f1495c2b3d4acc0a848d15310138a1fe68897a314b96f4b203` |
| 490 | opened | Lasna | `0xccd520ac542528ee22575801ffb9281134b17dd25c40c40d3966a340d6faf933` |
| 490 | requested | Base Sepolia | `0xc2b9f1cb54f3ad6415c89f8426ba7df6af9093357c3dd9e616e7578ac0b4301b` |
| 491 | opened | Lasna | `0x9f7a4a59ef883f66042a36c487259cdf65d503eb6696e319be31c096d0049044` |
| 491 | requested | Base Sepolia | `0xc5a098c73a67fcd98320383a41d7c88a8a9b477216fca7e7dec3dc1125e0b50b` |
| 492 | opened | Lasna | `0x3f20c89e5710276c9e984b4526f1a2aaad3d6af6ca5372a8502031e5f1196229` |
| 492 | requested | Base Sepolia | `0x30a767d4da5450c671b6c7c6702e16016a5a2f34998cc49a8a90f4015c50f3d5` |
| 493 | opened | Lasna | `0xb75703d544d7806058d8561f1cbf58ccfeb34bc67633c47aaaa5cf7f6621da7d` |
| 493 | requested | Base Sepolia | `0xbe092ee77501b180647ab66da0a7d866111224e6128669d7484ce1d64652a998` |
| 494 | opened | Lasna | `0x35800f0b8c88f8ed87244feb30859ce07586627d870e3ff9e0c18b47cc0f4f3f` |
| 494 | requested | Base Sepolia | `0xda503571257ad137df6c29ff763b484b37ec724f9231e90ba1a2a129e9565184` |
| 495 | opened | Lasna | `0x56174b403e2f232535c7dc3f71ea7163c2d017c797bf19a22a59be3d3e8b2e91` |
| 495 | requested | Base Sepolia | `0xf5a0a3187840b18451747d0244e1f06225def823ce1e2c1bb276be76d7fe7247` |
| 496 | opened | Lasna | `0x764551f88e3f371eec9e0fa226b4713f3349226cd7f5bee8f0ec16dacfaede50` |
| 496 | requested | Base Sepolia | `0x5a8a5cf7c2509957792a3427fd744049f536631e66fcfcd10ad23b31f7e48a7b` |
| 497 | opened | Lasna | `0x27e5c9d34b937e298420ca30f300f198034203de3b9f00a9756996f11fd42611` |
| 497 | requested | Base Sepolia | `0x484fb0e80c86184c79a4d60b03a4fe9cf4424998e6f8d8c66efd111aa9ef3f2f` |
| 498 | opened | Lasna | `0x49a6ddb09ce4f3a7c9f14ec336f586599483dfd86241e5497a71bdd6b94d1465` |
| 498 | requested | Base Sepolia | `0x3c7bc4e4245050f2a2245aa3e6f4ed843022952b6c02774ef4f9bfb9eaa046a2` |
| 499 | opened | Lasna | `0x4ee2081667fa2cc00effb0e6c58c6790f5ba3a3f1de58fdc0d115409acf674a5` |
| 499 | requested | Base Sepolia | `0xafe5024233623011fc5e066333f4c6acf0b35d8143358458c5c4712f38af9335` |
| 500 | opened | Lasna | `0x374f7417d6208b6c95d0f9b4861329d161322873cab5d306536d27c93f093265` |
| 500 | requested | Base Sepolia | `0xe69b93708c0160f25c7ae3763a58288500f281c9be6cb7d92c69f3dc2ff51ec0` |
| 501 | opened | Lasna | `0x36060c288e74090a114038bf6231fc58ed9dfe29742b4bbeef711085c857e449` |
| 501 | requested | Base Sepolia | `0x9f9cb5c2b359b06a56f101cb354854ace46982fb05d3f166ced6c6c420529ad8` |
| 502 | opened | Lasna | `0x5ee8a9d020c924a697ca57e8f50e6483da54bd3165d0f03679ad2fbb4587061b` |
| 502 | requested | Base Sepolia | `0xb721439fb55e47e99c5fd1d674ecddd72b99351bfa413d5c6ef4e95ebb242f92` |
| 502 | posted | Base Sepolia | `0x465e0991042f90e5b8edd807437b7b18653f74f927b71703aeccc4d8f6fde08f` |
| 502 | evaluated | Lasna | `0x8b9f78218af62e925d79c4d20b29b036fbcd82979a78d3e5e52880a600c4a795` |
| 502 | noTrade | Lasna | `0x8b9f78218af62e925d79c4d20b29b036fbcd82979a78d3e5e52880a600c4a795` |
| 503 | opened | Lasna | `0x884abedcec0dabcd01a3646c055bd54777fafb9abefcb23488ae6422a1c9a0ca` |
| 503 | requested | Base Sepolia | `0x1bf77d1ece0f286ac990ad3f58f1c208ed327b7077c86249d976633cc01c40c0` |
| 504 | opened | Lasna | `0x8844b9f0e6394fc97554616856aa6b38924a57ebc44faad0ba5ab9ec90ef96d2` |
| 504 | requested | Base Sepolia | `0x9f07e3041bfe6e9e81bfe4051dba2ac417f0be9e1ef61467787a87f84635d7e8` |
| 504 | posted | Base Sepolia | `0xe405d348abbd3b16cc6132840c103be35b1480cf4409ed9ff55d1b8d12736e15` |
| 504 | evaluated | Lasna | `0xf9482d6ea659aed69609711f0a7aa6cda5104fee84a49c7beb4c589c465f0f76` |
| 504 | noTrade | Lasna | `0xf9482d6ea659aed69609711f0a7aa6cda5104fee84a49c7beb4c589c465f0f76` |
| 505 | opened | Lasna | `0x345bd34f5a8ce7aae4ad20e0601c44dc9c1ae8311d1526a597a3681b2b029f33` |
| 505 | requested | Base Sepolia | `0xc03076230f48641df8e55ba2773b462f19c03fb2561399b8a0d35ae5401daf15` |
| 505 | posted | Base Sepolia | `0x4f766c965603f0f08162c6fca5874c0f724652ac6759eebf86056c724d0b9369` |
| 505 | evaluated | Lasna | `0x0a9ffed6cdf732f7973aaf60d43781c0b5f5cd1f7521b48053def9d1dc9075ce` |
| 505 | noTrade | Lasna | `0x0a9ffed6cdf732f7973aaf60d43781c0b5f5cd1f7521b48053def9d1dc9075ce` |
| 506 | opened | Lasna | `0x2cf7acd366547d684a762a593e17984a0ab642b5fa7d309d1078c2536ee496fd` |
| 506 | requested | Base Sepolia | `0x8b3c502199e7db5cf34cbfa0c28072b3272204aa10a30f84689298bebe38575c` |
| 507 | opened | Lasna | `0xd40b098717631ebd2a5fdc0a290a4ebcd09e32ad127a6cc16651fda90654db8e` |
| 507 | requested | Base Sepolia | `0xa2939c9aeea776cabb3c91034109403465bcd789f1a829306edddfccfd486c6d` |
| 508 | opened | Lasna | `0xa7c9da270a879eba635515bf0417c6b12d162c24a7a9ec7528322ccefb7da7cb` |
| 508 | requested | Base Sepolia | `0x683d5f6a081b22aa4dfeb020ce5d7da42d312870a712c1f5a384c6f824af8c18` |
| 509 | opened | Lasna | `0x2f0a354c57d50eaa308c15599b61d6998e282fad9cfb079287bf846f725beeeb` |
| 509 | requested | Base Sepolia | `0xf97b1fcad5cc53eab54eccea270dcf1c5e496c97fce1acc7de3bf62956f2cce9` |
| 510 | opened | Lasna | `0xad7f507265f034b4396cecc2c6df82c45c25d37dbd9fb4cd56f605933c4db53b` |
| 510 | requested | Base Sepolia | `0xb258f2563250ab5ce687134984dc2fb2072af6fb415148113dc6ee5cccce30b3` |
| 511 | opened | Lasna | `0x6115e5c02474dc45d0191a6a64e6bd1b68ada8883540a70f05953762a1d00d75` |
| 511 | requested | Base Sepolia | `0x0fa5af2996caff0979292d2d583d063f50408104f7ac27c866cf144d4e16db89` |
| 512 | opened | Lasna | `0xf8a909c8e7ccc021607d9f0fa278e4c37b851f6fcce032c640a7e5f686e6ca07` |
| 512 | requested | Base Sepolia | `0xf8b8b9bcd74cc8ed88e073e1e89b612f8b543cc46f635e7f1b5fac533c53f380` |
| 513 | opened | Lasna | `0x23a94f11b27cb1559ebd81934a9393a5916aaee356d3b98b45c00d74a430ef5f` |
| 513 | requested | Base Sepolia | `0xc36a777b0ccec3193c6654999a9bcf2354f6fd559f9bcbe089c154471f88384e` |
| 514 | opened | Lasna | `0x0c23b7c6f5d3c291719fe5ed5c0cdea0beb9cbeb2b50e1c721025149a8640ceb` |
| 514 | requested | Base Sepolia | `0xc3202fcb7d8510a015bbe4035d993031ee633cab16327a2b7185e1d14e779cb9` |
| 515 | opened | Lasna | `0xff86e36364af8d4c318b6fee06d118c750cd29af8a07fd461e22b746dd051599` |
| 515 | requested | Base Sepolia | `0x92c4854a35be434f93abe99442226c4ac3d3ed1bfeaaf13a05b52530a4deb462` |
| 516 | opened | Lasna | `0x8a84e6acf57413edf490fa77fe3b400edb733905ecb2252d2e355c63c0629287` |
| 516 | requested | Base Sepolia | `0xa078253f84a3c8f4b536a078884cba985da53d302941973f1ef2a410e8d8b399` |
| 517 | opened | Lasna | `0xaef7d36737b46b3af3ced558836783ed4bbd636a65f892786e0bdeb40c78c6ed` |
| 517 | requested | Base Sepolia | `0x9078f94958d200495afd8eca01d19753cae56799ce0bc0eb54bd08cfd05e9006` |
| 517 | posted | Base Sepolia | `0xea995f155a10ddf10f2500cce82143ef29930bc7fa2eeee7c18e3a3e4c0f7df5` |
| 517 | evaluated | Lasna | `0xdeffd260909a781f1f7bc6cdb4d0ff39cab66e6ffa9b0a24c7bdda3911b23a94` |
| 517 | noTrade | Lasna | `0xdeffd260909a781f1f7bc6cdb4d0ff39cab66e6ffa9b0a24c7bdda3911b23a94` |
| 518 | opened | Lasna | `0xdf4801a5eef701bb37e0ff2757cba1c910763906f8830f8781c68c4edf9460aa` |
| 518 | requested | Base Sepolia | `0x41c5ff474e39dd2fe4a34e87d5b907140b888f2a3e687981e270fc55d37e4c8f` |
| 519 | opened | Lasna | `0xab0ddbc3f0dea95fbdb59ccd74e89695e71dbb01554d3802348306a0b3e085c6` |
| 519 | requested | Base Sepolia | `0x4e44d0d06e4e8e74f5c5fd613376eba73b9e79aff3e931ba0cc0f6bf2ee32dc9` |
| 520 | opened | Lasna | `0x2072216a783fac3bf6d6fa16630d04400c8c76b0a019548f273747f0ed025903` |
| 520 | requested | Base Sepolia | `0x28205ce2c781df8339cffa589b66c01673550512d60635db0eea53bfdce06c56` |
| 521 | opened | Lasna | `0x6dd8eca834a0851217154546c2394eec00776af45066e9eca8fb09b6245476f2` |
| 521 | requested | Base Sepolia | `0xdff1ace201cd887deb61b23f97540dc0493e4fbe1827e7c2d690b24d7351ab75` |
| 522 | opened | Lasna | `0xbb3ef3919f24a9aa5cfd85451516c8363ce1808e25cbd8e00e474177936efdcd` |
| 522 | requested | Base Sepolia | `0x9a0874e3a9df8423c8d3927a28a98aa8812554ab4a05d5ab1b1c6246cb46c28d` |
| 522 | posted | Base Sepolia | `0xccd8637b810cd0e66bb18d0c6ebe00afe19bbfa6ea07e68a04e01ddb5e184b12` |
| 522 | evaluated | Lasna | `0xb7f46b006f31435d534c4c650d5c30fffcc78c16e398d6d646871609a4cc4a52` |
| 522 | noTrade | Lasna | `0xb7f46b006f31435d534c4c650d5c30fffcc78c16e398d6d646871609a4cc4a52` |
| 523 | opened | Lasna | `0xb067cb8739b706daf2bc831a17643378d94a8a5dc4499c9c5bf001f871bf5158` |
| 523 | requested | Base Sepolia | `0xc5cfdbea4b4df40b0d42becdb7b0d1474b562f624536e95faed4345197a4daa2` |
| 524 | opened | Lasna | `0x45cbd11bbc30f64fcca7a854cf30ea2da6c37a509aade1ab3c556747de8134d9` |
| 524 | requested | Base Sepolia | `0x2c60bbe1af480863858e6e351ee786e9ec0d2711cb94e70cb46e3187888e378c` |
| 525 | opened | Lasna | `0xffc54cf783154d56e4c42bd8e53b64c615230797216b1dea8ca9ed1cb1333e70` |
| 525 | requested | Base Sepolia | `0xadfd28401893801330b7329da246b1cc2610f163ff0d55b65c263ff49ec42635` |
| 526 | opened | Lasna | `0x254d3c996552b948a9f5ac2ab11c68f34e4ccf0364bc9a0b11cfa5a4e53130e4` |
| 526 | requested | Base Sepolia | `0xcf1a12307578d11c2e1d176a298a0e6b86fb2888f24a5d6df93212f485dbe96d` |
| 527 | opened | Lasna | `0xa525cbb1decb67ee418cb0ee7dec10194af43b70075ec4066745490cf2582ea1` |
| 527 | requested | Base Sepolia | `0x10700f8ed44c7ca7ccb05f0107b8723ebe7939793aa86e624972f92f5d526495` |
| 528 | opened | Lasna | `0xf8ab103ba1dcf3a0bdb75c91b697618f8aa43b35c20b20486b68021d84c84218` |
| 528 | requested | Base Sepolia | `0x0f8a556fc4c0f03df9a632145e92ea7c5a81fc913f5a9112a02109c37914f52b` |
| 528 | posted | Base Sepolia | `0xbf803c80b26b3a446929fe00322164b933eefef8f095f76b94b4050f2c21bdd4` |
| 528 | evaluated | Lasna | `0x1ad8a58ba66954ec158666a2f4ee4cd8a0a541bc93c255d2a4b6948843b9ce40` |
| 528 | noTrade | Lasna | `0x1ad8a58ba66954ec158666a2f4ee4cd8a0a541bc93c255d2a4b6948843b9ce40` |
| 529 | opened | Lasna | `0x724a5f3506d74b1f7f1a4a80af02839a1a30ee96ad8b8a79f2254787c8f3f10c` |
| 529 | requested | Base Sepolia | `0x1fbfd4cb0ec3e76aa4b8bd2e989d7acfd6eabe481f48912faf3615604253169f` |
| 530 | opened | Lasna | `0x57df66f1f6efc74c07895241daa55e898201578e6d14bb87f78ee713b2965135` |
| 530 | requested | Base Sepolia | `0xb64e94646e83f0120ffacdbcfb1eccd6e8574d642283d646aeade644ba5f0b89` |
| 531 | opened | Lasna | `0x5f9b9f4113e4b186b79d5f7fb5f43a3ebbf2ab044d368936375aa694d8785143` |
| 531 | requested | Base Sepolia | `0x87b689eb3893ce93d0f70caca128f58c3f5795a63f91bf2f5cce32cb1494babd` |
| 531 | posted | Base Sepolia | `0xa652f74ea835be344254efb9cd0fa69c1a0294772c9ebfac4d4cec3286188231` |
| 531 | evaluated | Lasna | `0x3d50a8c3364e13b1041fe8aea7dff33331cf9a433c5730ffb61037dc03763a08` |
| 531 | noTrade | Lasna | `0x3d50a8c3364e13b1041fe8aea7dff33331cf9a433c5730ffb61037dc03763a08` |
| 532 | opened | Lasna | `0x6f66d951569ee879b1938ee1814cfa0899879076840847738db24c3c78f1bf4a` |
| 532 | requested | Base Sepolia | `0xa23cab492ee09f5ed1dc500cda68f2be52aa5b09aaa42b0ad5fd0cc74b3115e5` |
| 532 | posted | Base Sepolia | `0xba7f9f96bb4a80c85ab553e00fd092a129a4217b82e4aa3db5a4839e295656ff` |
| 532 | evaluated | Lasna | `0x38ed218fbb6c1316a1d6ae2d319360683d0916901b3e0814880898206e946ed2` |
| 532 | noTrade | Lasna | `0x38ed218fbb6c1316a1d6ae2d319360683d0916901b3e0814880898206e946ed2` |
| 533 | opened | Lasna | `0x514be5c2f5178a03da72317c219be824f9968e1a4ecf580863eaca1edfcea711` |
| 533 | requested | Base Sepolia | `0xd63eb004bdb1136405e5992bce95544dba7329215be9e8fb87a6d1acdaf40522` |
| 533 | posted | Base Sepolia | `0xcfb911ee956f29f9c1b378249abc62acbf67510bad0523766132744fd9523822` |
| 533 | evaluated | Lasna | `0xd5f55e985e8d36a258ef1a1d57aca6617e095f03b040786c02de8f8aa9d59300` |
| 533 | noTrade | Lasna | `0xd5f55e985e8d36a258ef1a1d57aca6617e095f03b040786c02de8f8aa9d59300` |
| 534 | opened | Lasna | `0x82b20bb73705242bb50c6847cc1c4b0af6eb9458090d3808b321e9f7637a2d2b` |
| 534 | requested | Base Sepolia | `0x84b40a384089712305d0d14904351a57032be06d75f5fcbc2bcf3f35de030277` |
| 534 | posted | Base Sepolia | `0xcb5122fe57e252cae50aa38411f19deec93be5e0411ea7ab995fda67e2eaae7b` |
| 534 | evaluated | Lasna | `0xf02a25ccf3fe8d19fc2a0b9172e73ed7b19616b9ef083b2dc4421a15e7a74bb2` |
| 534 | noTrade | Lasna | `0xf02a25ccf3fe8d19fc2a0b9172e73ed7b19616b9ef083b2dc4421a15e7a74bb2` |
| 535 | opened | Lasna | `0x011aa84ed352e52ad8a5620168b8ea53d8a5f27458755a21f16793cedaa4fb05` |
| 535 | requested | Base Sepolia | `0x94df67671329d575addbe26cab51240e110c5b53cd4b3c1f0b5ef6429c905ba1` |
| 535 | posted | Base Sepolia | `0x9bba13ea58f7f10452d4e1d8b31acc8cc36c7eff6597301a0f8ae31b323ea814` |
| 535 | evaluated | Lasna | `0xaa4449c4716d7db4661a9e16b05b4387e4b3665a24bdc16e263fac8e7c4b7fbe` |
| 535 | noTrade | Lasna | `0xaa4449c4716d7db4661a9e16b05b4387e4b3665a24bdc16e263fac8e7c4b7fbe` |
| 536 | opened | Lasna | `0x3e9bad45ede459c2d263421fcb8659e4f3f7f856ee3f5e5e0056c77438976622` |
| 536 | requested | Base Sepolia | `0xd477035d4975199855b144feb4998d3b5d62b56b378957492b32566ec801e56a` |
| 536 | posted | Base Sepolia | `0xc3ca24696287fae593c66ee1fe847aa2b26249d7e725705915935d87a2ed2e3b` |
| 536 | evaluated | Lasna | `0x5b8227440ebda9aaa485f6a64b7b29dd1e9c0106a95b53f62fb6dd5a4e84c40b` |
| 536 | noTrade | Lasna | `0x5b8227440ebda9aaa485f6a64b7b29dd1e9c0106a95b53f62fb6dd5a4e84c40b` |
| 537 | opened | Lasna | `0x4deed360133de379c4a65a05844d1970ec44489503f58aa3912b09d295a06518` |
| 537 | requested | Base Sepolia | `0x69c556e57d578e63d07715cebbf96c5858e793b16268e9ca74444dcbb330b712` |
| 537 | posted | Base Sepolia | `0x0b92256574defbc2abc4dc199f432f36e5fa24d2b1fdc48adcc0f45a9006b385` |
| 537 | evaluated | Lasna | `0x8ee9a1002ed5bd66e181f567f0564d865ab1a4e8a18769133c8b128ec34b1edb` |
| 537 | noTrade | Lasna | `0x8ee9a1002ed5bd66e181f567f0564d865ab1a4e8a18769133c8b128ec34b1edb` |
| 538 | opened | Lasna | `0xe31e26ae3532328a4f6ab1464d303201978fae7cb83e04506ba63384f40a1086` |
| 538 | requested | Base Sepolia | `0x375215c9fa86a7c5d03597577e1cb17b9ad934fc71e0d4562bf47e2752571d26` |
| 538 | posted | Base Sepolia | `0x2515df3a2ac3fa93eb93f3417abc2990297f43ffa242701c3cda160ae5c47f90` |
| 538 | evaluated | Lasna | `0x6a5ef987c79500d87576dd5919e271334fe045c22d2ca6ffd3715d38cca8adce` |
| 538 | noTrade | Lasna | `0x6a5ef987c79500d87576dd5919e271334fe045c22d2ca6ffd3715d38cca8adce` |
| 539 | opened | Lasna | `0x2bd156fb2a8688354aef56e8f1078eff155a60f70d49bd7d426b71d7ce84df3a` |
| 539 | requested | Base Sepolia | `0xd7f188bc93f2b26d1104a9565ed30893a2b9ee83c470acd2147baab1a8a4b02f` |
| 539 | posted | Base Sepolia | `0xb9101555c31c87d1a21d309cb3e51879c4af4c852063578626ccccb51ef6442e` |
| 539 | evaluated | Lasna | `0x3e069a1e6de68376cb8e5ca23a69aae65dd3e0f74852809f80fd6cc553e3fd9a` |
| 539 | noTrade | Lasna | `0x3e069a1e6de68376cb8e5ca23a69aae65dd3e0f74852809f80fd6cc553e3fd9a` |
| 540 | opened | Lasna | `0xdfd8d6fc1298f6b0652d58e57b9c8ca235bacdc819c7689556b56999cb37f78f` |
| 540 | requested | Base Sepolia | `0x4affe4c84e16d6a9de2c6e3a24f0dc3b48ecc60678dbb79262ea26acc1b62eb3` |
| 540 | posted | Base Sepolia | `0xf57232c1412f4fe5b5c06ba2e1f17adf0b54fdfb7c04b470967a2f1f43df017b` |
| 540 | evaluated | Lasna | `0xb457b0cf1f6dd122c2a67bd24dd353245faee861c4c86b8841684f0595db62c7` |
| 540 | noTrade | Lasna | `0xb457b0cf1f6dd122c2a67bd24dd353245faee861c4c86b8841684f0595db62c7` |
| 541 | opened | Lasna | `0xf92061466b1feeb0c7b0ec87e5c600b57ee2af31d0c12e514c6a9dd4207bf8d6` |
| 541 | requested | Base Sepolia | `0x1971ff55d861383f3d261cbe95d4383648ffad6284c2f6d81239f4ef06ca75cd` |
| 541 | posted | Base Sepolia | `0x4359bbb2d899dfa8a3a56f8e7cf2de67456449f0ad3d44da0055e5a75d8dafb3` |
| 541 | evaluated | Lasna | `0x6c3955d0688257e0c803ab9deca35d24aca1ae440a00c780651ac47dceb34fbc` |
| 541 | noTrade | Lasna | `0x6c3955d0688257e0c803ab9deca35d24aca1ae440a00c780651ac47dceb34fbc` |
| 542 | opened | Lasna | `0x7288b3cd46dfc1b17fcebde0954a716a5252f92a7d349fd37982a59c2911cd4d` |
| 542 | requested | Base Sepolia | `0x66eaa7cbd2d207d1edaff46dd372bfcadedd3de4075210f1ce6d0f17dc601caa` |
| 542 | posted | Base Sepolia | `0x053df4d3791b9ee2defc2976468838164616f23ca90eb93761c3ad37e7863c4d` |
| 542 | evaluated | Lasna | `0x69befc915d052d7aca3e75869de79538c89fc943e7509652aa66ce29cfe4df8b` |
| 542 | noTrade | Lasna | `0x69befc915d052d7aca3e75869de79538c89fc943e7509652aa66ce29cfe4df8b` |
| 543 | opened | Lasna | `0x57e4c5baf3d49c9b6587e27040b9d91cd8d1bf34b04d5c751728fc729e4d78d7` |
| 543 | requested | Base Sepolia | `0x1ef87cf9ac4bde02ea641462d801478356b7c32bc7ce5e1e7fe54704fdda7903` |
| 543 | posted | Base Sepolia | `0x272bb0d3aac7612b3dbdeb5610d1c5959927eef1b099bc759d1b6bd70be3e4ab` |
| 543 | evaluated | Lasna | `0x3420cdb61e218964f7210548fe2320a76bd347202a16d2d333533f3759587044` |
| 543 | noTrade | Lasna | `0x3420cdb61e218964f7210548fe2320a76bd347202a16d2d333533f3759587044` |
| 544 | opened | Lasna | `0x10ef29cda957d51d9522541639296520a5245e5622a43ae471b982a2a8e9ae44` |
| 544 | requested | Base Sepolia | `0xca8f680415069aa9a3901a552046b6c52a698270af1ff11e6b3175719671b59d` |
| 544 | posted | Base Sepolia | `0x006defd7ea175d6527b42458930dc9921cb1ad88b7f73e778fe1f48505aec9d9` |
| 544 | evaluated | Lasna | `0xb831a4d33ad7c50d1e86430fd947c5421ca1dcf8f64644b67acfabd48543347c` |
| 544 | noTrade | Lasna | `0xb831a4d33ad7c50d1e86430fd947c5421ca1dcf8f64644b67acfabd48543347c` |
| 545 | opened | Lasna | `0xbfbccf84ca8e1d6be1c3a2365437cc18eb8c68073903452782d8d562c6811771` |
| 545 | requested | Base Sepolia | `0xac65261419b286cdca9fdd205d05bbe66d1b47d27a702a93fdc9b07e17e794d3` |
| 545 | posted | Base Sepolia | `0xa19f210e21dcc66b740479c7341ae70dcafb779e67062bc26a8f248059f78c13` |
| 545 | evaluated | Lasna | `0xef9ef4cb4bd56a3c6be2e3dd7820eec409c0384dbe722cf01df638bbe3288513` |
| 545 | noTrade | Lasna | `0xef9ef4cb4bd56a3c6be2e3dd7820eec409c0384dbe722cf01df638bbe3288513` |
| 546 | opened | Lasna | `0x38d7b1327c683717086254187683e993b84e8fd53010cc82f02dd7bf25e44890` |
| 546 | requested | Base Sepolia | `0xdb5c1bdb207bdd4be9895f3369f8ef76f4d0a058931987cef81d213d452831c0` |
| 546 | posted | Base Sepolia | `0x5c9c5cae7cda6e152a873616a73783fc0803110003ab86c917c760e98255077d` |
| 546 | evaluated | Lasna | `0xea6c99e63a76df001e9dea6b9bcf32fde54a3fbfb94c31ed18cc2e3ea7a132e2` |
| 546 | noTrade | Lasna | `0xea6c99e63a76df001e9dea6b9bcf32fde54a3fbfb94c31ed18cc2e3ea7a132e2` |
| 547 | opened | Lasna | `0xcb4e8e3b0976f6d19cca0a61fcb731e2a0477d4013d348b90be08197b6dbab4e` |
| 547 | requested | Base Sepolia | `0x16c6c402358e6acb96b77673fcab45428c1495b7dce523f098b3a95920321eaa` |
| 547 | posted | Base Sepolia | `0x13dd87dfc5f431e7a63ad68e38f285946ca3e988dd5c1ba5c5db43bd15bc39bc` |
| 547 | evaluated | Lasna | `0x0469eae200787fa23785ed5b3aa3b026b444f1bac71fa80899da56d64e22b187` |
| 547 | noTrade | Lasna | `0x0469eae200787fa23785ed5b3aa3b026b444f1bac71fa80899da56d64e22b187` |
| 548 | opened | Lasna | `0x42b58807e3adf55250130c945766a95d2d5f09658d18204ca6242a82f2f4a3c7` |
| 548 | requested | Base Sepolia | `0x8788c9043fff0d4c03d16f1b882e2c598d6a285f3d2a298080cfd89df27cc6e2` |
| 548 | posted | Base Sepolia | `0xb5362ffa0b56e0df077cc85629143039ef93cae1b930506106f3977a44f4b0aa` |
| 548 | evaluated | Lasna | `0xa902304a5a38191a731a86d6079311489575d19188e6977da44e0bb6e6c5f0d9` |
| 548 | noTrade | Lasna | `0xa902304a5a38191a731a86d6079311489575d19188e6977da44e0bb6e6c5f0d9` |
| 549 | opened | Lasna | `0x28f35d1d32b8ba13f433c463661f062da532d000e56d5770a6c8067d76a4866e` |
| 549 | requested | Base Sepolia | `0x2047356ff66c8f22e48dc7226cf9fcef937947d1b2b9fc0c97ee4a60419f49dd` |
| 549 | posted | Base Sepolia | `0x02b50548fefae5fb35dffc02a0e46181f79e621da4c7705ee9d4da6810e8ecd2` |
| 549 | evaluated | Lasna | `0xeb01b9efc0322a891a2b0c4fc048aed3fbda42ba3c1adccf5222c15dabaa3c8a` |
| 549 | noTrade | Lasna | `0xeb01b9efc0322a891a2b0c4fc048aed3fbda42ba3c1adccf5222c15dabaa3c8a` |
| 550 | opened | Lasna | `0x13c8a8dab290cf2ee73fc253f9fc0a57d0d9f2a8e4c1dc04f24d30f54554cbdb` |
| 550 | requested | Base Sepolia | `0xc66f5d07e0f7d5a1f307821a76acbf024d8c875322a7f70711f97ee0dcb1a7fa` |
| 550 | posted | Base Sepolia | `0x470d1baa64fd62017a57bd3e69d7f8b79d041ee03397991424f9fd6bb21b2e8e` |
| 550 | evaluated | Lasna | `0xc38bda6d76140625f9698f2b411a06372ef53c94e2628557940e569bf23e97bf` |
| 550 | noTrade | Lasna | `0xc38bda6d76140625f9698f2b411a06372ef53c94e2628557940e569bf23e97bf` |
| 551 | opened | Lasna | `0x90628a413846ae3bafb6defbde2763b1b4b6af628357ddb66af946f352af7676` |
| 551 | requested | Base Sepolia | `0x8811e0a50ebaabd689470bbd263132ef3a2c16bdd36737ef81fbb685b86d90e0` |
| 551 | posted | Base Sepolia | `0x600a497743979fef9627c7e64494133172b79336315057fd174b25f9e5d28932` |
| 551 | evaluated | Lasna | `0xaabe00b25796a0ee6198b3387a3b1fc4dd1f64d041fb770e1848ee25d7e91338` |
| 551 | noTrade | Lasna | `0xaabe00b25796a0ee6198b3387a3b1fc4dd1f64d041fb770e1848ee25d7e91338` |
| 552 | opened | Lasna | `0xa135b14f7e1d345a0127f7d4c0c4262b429f8932cd610a2b33ae8999f626a079` |
| 552 | requested | Base Sepolia | `0xd6649d0e56874a3444b0a6d6916a4d36408323f9cc7e0f22c50d1859aa8e1cd9` |
| 552 | posted | Base Sepolia | `0x9a91f30c6027835e04d78e5f2968d2e1d69c32e110502351c1fab3d67b1dd7d0` |
| 552 | evaluated | Lasna | `0xbc685982ddfe212f4a6f6d8c74940d282ecfecb54f5b9e455756b8f0b22ce1c0` |
| 552 | noTrade | Lasna | `0xbc685982ddfe212f4a6f6d8c74940d282ecfecb54f5b9e455756b8f0b22ce1c0` |
| 553 | opened | Lasna | `0xc7959aea107746f383cc610f0db3f08d1ef54da3e9207c70dd34bb6d3468b3d6` |
| 553 | requested | Base Sepolia | `0xc1a35bd7cad1e1a0cc0d7766179ca775638b4b3be3b93e6a3a4b12d080ec8b71` |
| 553 | posted | Base Sepolia | `0x426a3a179b4d6511039a9d74929de8a226e012ba8f281d18ecb516fc6e5e9cce` |
| 553 | evaluated | Lasna | `0x9acd94ac3c451c1265f2b707188a3bd7a1236af2571fb453208c10a93b2a41b6` |
| 553 | noTrade | Lasna | `0x9acd94ac3c451c1265f2b707188a3bd7a1236af2571fb453208c10a93b2a41b6` |
| 554 | opened | Lasna | `0x2ce824413c779a94354a487bc2d42889106a77ec055cb3a4a6743eb4ab2cf32f` |
| 554 | requested | Base Sepolia | `0x23034ea577f979b09a7058db5c503833576bf859dad30ced90ca3ef6f51ca8fe` |
| 554 | posted | Base Sepolia | `0x875d6f31f8ad54273706fc0f90f3ab4009d23147f03b92233d972015c8a1f77a` |
| 554 | evaluated | Lasna | `0x4929535956977ab62ca80f34ca1d11b4edeeb9e66f0266b8d591cc726550e087` |
| 554 | noTrade | Lasna | `0x4929535956977ab62ca80f34ca1d11b4edeeb9e66f0266b8d591cc726550e087` |
| 555 | opened | Lasna | `0x4937d8e03d4b1846910580981fead87338fe4ea4cbbfcd2030c4734bc98bfd38` |
| 555 | requested | Base Sepolia | `0xdbf9a159e54adb1a547324b0f47ec15f983e2602a466ade09e95aecbb812be05` |
| 555 | posted | Base Sepolia | `0xb81a40cd5a867f9827410b86e6c1b5f96ddbb25747438f02ab0cb50d33b66ca1` |
| 555 | evaluated | Lasna | `0xe80e5ca625da94ea122739c3abef1b77eeb07b7b1f0f9a2038d55d4b5eef83b8` |
| 555 | noTrade | Lasna | `0xe80e5ca625da94ea122739c3abef1b77eeb07b7b1f0f9a2038d55d4b5eef83b8` |
| 556 | opened | Lasna | `0xbe1ddd0592f4fa159cd06a8a39547e96a74b414166f94547e8cd1b9cf2ecf532` |
| 556 | requested | Base Sepolia | `0xe918c34b6d14f8cc7e372b7954e2aaf908a80a4729fd2b86a6108171d1163f30` |
| 556 | posted | Base Sepolia | `0x35f8b9a20e5d7d9cc2a62d3c6c385d576aa470efb9d02b3c59e8e3ccfc4db3db` |
| 556 | evaluated | Lasna | `0xc7810a662072d7887d6c57435e6070c90765e248b00f247746747249456895ff` |
| 556 | noTrade | Lasna | `0xc7810a662072d7887d6c57435e6070c90765e248b00f247746747249456895ff` |
| 557 | opened | Lasna | `0xe293393475106c3dc22336203d6c6c5c215319e97ce5e00434e7480d4ca27ef0` |
| 557 | requested | Base Sepolia | `0xd35017908f5ea78e64938d67d2c16962495077bd16fe54621a98742e97dce90b` |
| 557 | posted | Base Sepolia | `0xca1eeef807342b5177a4fada21d511b193e830c4d5b12b4b38be93c7948df3da` |
| 557 | evaluated | Lasna | `0xdf6241a00b45e6c2c066e0f96697be8b0139d6ae46f5feaede1cc8fc0ced0cf9` |
| 557 | noTrade | Lasna | `0xdf6241a00b45e6c2c066e0f96697be8b0139d6ae46f5feaede1cc8fc0ced0cf9` |
| 558 | opened | Lasna | `0xeb9bf606d62182b26165b052bace8005dff536c6f5d12c9f253e7889218a0bfd` |
| 558 | requested | Base Sepolia | `0x3c7635973d118929eca5d4e2e34f92ecb225882818bd5ede663d5b42198bc2e0` |
| 558 | posted | Base Sepolia | `0xc50f6dc33b8f8962727e8d83249dab90130ce9693096cd3397059d8a298f600a` |
| 558 | evaluated | Lasna | `0xed8cda0bbd87905724b738b34d3c24ed050951c37948b5e64d4b418856b4bd19` |
| 558 | noTrade | Lasna | `0xed8cda0bbd87905724b738b34d3c24ed050951c37948b5e64d4b418856b4bd19` |
| 559 | opened | Lasna | `0xb6fd7bfe99ece44e201541e49d753f2c8a2bff5de3d2dca298308e809a3d9ae3` |
| 559 | requested | Base Sepolia | `0x8c110a6b0298b22cd0b62b43e20feb742635c4fa52e3c351a30263151038ebf9` |
| 559 | posted | Base Sepolia | `0xb164dbdf5d19624b62596a51175eee3896be028566ce0089142a3a356d0e899a` |
| 559 | evaluated | Lasna | `0x0cac6cb558a51429093ed6aec72672b25d37f7c37e2cf9810c57898555218dfd` |
| 559 | noTrade | Lasna | `0x0cac6cb558a51429093ed6aec72672b25d37f7c37e2cf9810c57898555218dfd` |
| 560 | opened | Lasna | `0x1290ce73a6b62607f881885a25741920dc8012fbde3f5e53702ab1ca20997d87` |
| 560 | requested | Base Sepolia | `0x1b9cd97d639cb2c6751548c7d24f24a9fb63c76b48651e76b1ff2436bd0638fc` |
| 560 | posted | Base Sepolia | `0xea4d12061d74aa36b1c7f07a041fbcec62a4aeab9e05b09239294d331531aa04` |
| 560 | evaluated | Lasna | `0x7efa0c01a67ae8542a73dd3277038feeb63ad2bde5b1ca3b314a7c161c1c0fb8` |
| 560 | noTrade | Lasna | `0x7efa0c01a67ae8542a73dd3277038feeb63ad2bde5b1ca3b314a7c161c1c0fb8` |
| 561 | opened | Lasna | `0x438faa02ca0ac88593d0fcd99a03317103751b443a77daacd8ca9b3449039338` |
| 561 | requested | Base Sepolia | `0x73e1fb1e00880e93f7f613c85f21553fc8b9132632d900d21b17eab3c38713d2` |
| 561 | posted | Base Sepolia | `0x3fc5604ba2049013cb8682d480978bf2db10dc3064ebaaefc9b896c8f13a31da` |
| 561 | evaluated | Lasna | `0x301881724e949d57d571f902646d1db67ee372b88e1e5ca6b7c06e9e1f419f72` |
| 561 | noTrade | Lasna | `0x301881724e949d57d571f902646d1db67ee372b88e1e5ca6b7c06e9e1f419f72` |
| 562 | opened | Lasna | `0x96c5b72b5b76c9b5a6fe3bccb532b9245d71e9c684edc0da1f3ccb9e2dd30c4c` |
| 562 | requested | Base Sepolia | `0xc0ddac9f7dd8c7c22bc6aaba2d9bde2ae393f3f45ae2576e05d345b803fe58ce` |
| 562 | posted | Base Sepolia | `0x498dcf582b7bc432511a9e4836ce60cdbe25829bf37d645304c3751ba7802355` |
| 562 | evaluated | Lasna | `0x940974a6f33ac39a7c439389a9e3a49abb113d4396495e192816ea83f4f83ef0` |
| 562 | noTrade | Lasna | `0x940974a6f33ac39a7c439389a9e3a49abb113d4396495e192816ea83f4f83ef0` |
| 563 | opened | Lasna | `0xc676305967a2986bebc60e6adfb85cf40ac11dbe36aff1f6dbf07baf96cf327e` |
| 563 | requested | Base Sepolia | `0x26abaee0df1402b11e8fd739a61da6a50d782d7287576851cbab22c5d74660dd` |
| 563 | posted | Base Sepolia | `0xeab72bd4396775e0176b88d71c3652b867869d6960e7e98db87f3d6d084b6b58` |
| 563 | evaluated | Lasna | `0x5949e868718a7aa96261344c7cfa0ab6cf0205e7440999b291e24eeff53678eb` |
| 563 | noTrade | Lasna | `0x5949e868718a7aa96261344c7cfa0ab6cf0205e7440999b291e24eeff53678eb` |
| 564 | opened | Lasna | `0xff26e03449556a1082cdd60985a70ef0a74cee77a69da928edd5571a4d503986` |
| 564 | requested | Base Sepolia | `0x98dd493e088a04d97ca4928a581ef69ae3f665092692558bfe571d43864e0513` |
| 564 | posted | Base Sepolia | `0x8a5e9331715eef3442704d776655f43d0a20e2beef68a05f2b027534fae9d0e0` |
| 564 | evaluated | Lasna | `0x5cea74090e0d522c2b5eff42de917398a0125b1d0f3e57ac7e30bf8113d97308` |
| 564 | noTrade | Lasna | `0x5cea74090e0d522c2b5eff42de917398a0125b1d0f3e57ac7e30bf8113d97308` |
| 565 | opened | Lasna | `0xa1131747afa7bb141e71e2b6a6c282e5a0d35a788849c26746fe4737901aa9d6` |
| 565 | requested | Base Sepolia | `0x97e6215a3c9de563d84af6cba41536d0a237677a790cfff0b69faabfd5485b04` |
| 565 | posted | Base Sepolia | `0xad0fa6e9ac9f6c292e8abca91b8496e87e1ff72851de4212d72d116a272a7f89` |
| 565 | evaluated | Lasna | `0xf37626e0a67c79fea6494059b50a230e84a19713881196081d0e2a3fbabfbb71` |
| 565 | noTrade | Lasna | `0xf37626e0a67c79fea6494059b50a230e84a19713881196081d0e2a3fbabfbb71` |
| 566 | opened | Lasna | `0xd952ea0abac65caa72d0cae9851b1cd05c1d0cc0f7cde09dc418fd6ea89a02d7` |
| 566 | requested | Base Sepolia | `0x692faa0b6fd45a54f53feed9f22506791782490b4aa3aea21a7d927049d06b01` |
| 566 | posted | Base Sepolia | `0x4bd5d4c443982cdc994304e0c39fbab7205dbcb1bd212290dd717a89d511b667` |
| 566 | evaluated | Lasna | `0xa37236ba51f4e9148ae91e33628fface1776250df7259b4b20d97b13421a1787` |
| 566 | noTrade | Lasna | `0xa37236ba51f4e9148ae91e33628fface1776250df7259b4b20d97b13421a1787` |
| 567 | opened | Lasna | `0xa9358c83e58dd600211ae11ff5252342ca174fe5140d173712b14c120939cc17` |
| 567 | requested | Base Sepolia | `0xf9b27a71a55f82e5d7cfd2561ffdacbfb9d23e4fea747394f55db8e0e9bd5b75` |
| 567 | posted | Base Sepolia | `0x8e4a3287b41b421d0a4bb597f8db2dc8e695951151fe2f489716103f842db2d7` |
| 567 | evaluated | Lasna | `0xa5084a3b2cd983988f3fca83153814d37cc9f3cf50beb86a6db6f6ff52d2da0e` |
| 567 | noTrade | Lasna | `0xa5084a3b2cd983988f3fca83153814d37cc9f3cf50beb86a6db6f6ff52d2da0e` |
