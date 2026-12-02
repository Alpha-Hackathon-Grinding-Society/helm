# Demo script

The video is a **screen recording of the live system**. Nothing in it is a mock-up: every
number on screen was read from a testnet while the recording was running, and every
transaction hash it shows was opened on a public block explorer.

- **File:** [`helm-demo.mp4`](helm-demo.mp4) — 1.71 MB, 1280×720, H.264, **128.28 seconds
  (2 min 08 s)**, sha256 `88ea643b4750e043496d0a4847814c2f4843788da58e1229ad48d448fd7ccc64`
- **Live URL:** <https://helm-dashboard-six.vercel.app/helm-demo.mp4>
- **Recorded by:** [`scripts/demo-video.mjs`](../scripts/demo-video.mjs), committed so the
  video can be re-recorded rather than merely re-uploaded
- **Silent.** There is no narration: the video carries its argument in title cards and in
  the interface itself, and every caption is a sentence a judge can read without audio.
  (The build environment has no speech-synthesis engine, and the alternative — shipping a
  video with a synthetic voice reading numbers — was judged worse than no voice at all.)

## The four things the submission asks the demo to show

| Asked for | Where it is in the video | What is on screen |
| --- | --- | --- |
| The problem | 0:00–0:21 | Title card, then the live dashboard: a model picks the split, but the limits were signed by the owner. |
| The live Reactive cross-chain architecture | 0:21–0:30 | `/policy`: the six limits the contract enforces on Lasna, and the vault on Base Sepolia that only the enforcer can move. |
| Real transaction proofs | 0:30–1:13 | The clamp and the refusal, each on the Lasna explorer with its log's topic0, plus the confirmed Base Sepolia destination transaction the clamp caused. |
| The live dashboard, with one clamped and one rejected proposal | 1:13–1:50 | `/cycles`: Cycle 19 refused as `STALE`, then Cycle 7 clamped 9669 → 4000 bps and executed, each with the event name, topic0 and plain-English explanation. |

The backtest follows at 1:50–2:00, including the column where Helm loses.

## Shot by shot

Timings are read off the recording, not off the script that produced it.

| # | Time | Screen | What a judge is meant to take away |
| --- | --- | --- | --- |
| 1 | 0:00–0:04 | Title card: **A model can pick the trade. It must not set the limit.** | The claim, in one line. |
| 2 | 0:04–0:10 | Title card lines: a neural network splits a stablecoin vault; the owner signs the envelope once; Helm is the contract between them on Lasna and Base Sepolia | The mechanism, before any detail. |
| 3 | 0:10–0:21 | Dashboard home, live | The real system: the current split (100% lending), the envelope, the chain-read timestamp. |
| 4 | 0:21–0:26 | Title card: **Two chains. One contract that decides.** | Section marker. |
| 5 | 0:26–0:30 | Dashboard `/policy` | The six limits, with what each one stops. The agent never learns where they are. |
| 6 | 0:30–0:38 | Title card: **The model asked for 96.69%. The contract allowed 40.00%.** | The clamp, stated before the proof. |
| 7 | 0:38–0:50 | Lasna explorer, the clamp transaction | The `// LOGS` section, scrolled to the enforcer's `ProposalClamped` log: topic0 `0xf98f1b25…fb70`, next to `ProposalEvaluated` (`0xbf74832b…`). The card explains why the explorer shows a topic instead of a name. |
| 8 | 0:50–0:57 | Lasna explorer, same page | `// CALLBACKS [1]`: Base Sepolia (84532), all five states green, **CONFIRMED**, destination tx `0xca0880…46d0ff`. This is the cross-chain leg, attested on the origin chain. |
| 9 | 0:57–1:03 | Title card: **The model was late. The contract refused it.** | The rejection, stated before the proof. |
| 10 | 1:03–1:13 | Lasna explorer, the refusal transaction | The `ProposalRejected` log: topic0 `0xa1f0ce68…`, reason `STALE`, no funds moved. |
| 11 | 1:13–1:16 | Title card: **Read it off the chain, cycle by cycle.** | Section marker. |
| 12 | 1:16–1:35 | Dashboard `/cycles`, Cycle 19 | The same refusal in the log: model 88.98%, enforced `—` (the contract never judged the number), clamp mask `—`, `refused: STALE`, `ProposalRejected`, topic0 `0xa1f0ce68…`, latency 627893 ms against the 600 s freshness window, and the plain-English explanation. |
| 13 | 1:35–1:50 | Dashboard `/cycles`, Cycle 7 | The clamp in the log: model 96.69%, enforced 40.00%, `LP_ABOVE_MAX`, `ProposalClamped`, topic0 `0xf98f1b25…`, verdict tx `0x0ed24a…`, rebalance tx `0xca0880…`, and the explanation. |
| 14 | 1:50–2:00 | Title card, then `/backtest` | Out of sample: Helm −4.96%, `best rate now` −25.66%, `static 50/50` −6.68%, `all lending` +0.19%, `all LP` −13.56%. The page says plainly that Helm loses to doing nothing on this window, which is why: the price fell 25.65% over the evaluation region. |
| 15 | 2:00–2:08 | Close card | Where the code, the proof bundle and the reproduction script are. |

## Why the explorer shows topics, not names

Reactscan does not have this contract's ABI registered, so it prints the raw `topic0` of
our logs instead of their names. That is why the title card and the cycle page both carry
the topic next to the name: `keccak256("ProposalClamped(uint256,uint256,uint256,uint8)")`
is `0xf98f1b25…fb70`, and the log on the explorer's page can be matched to it by eye.
`agent/tests/test_event_topics.py` checks the same equality in the repository, and the
dashboard refuses to print an event name when the topic does not match.

The refusal's reason byte is `0x04` (`STALE`). Reactscan's raw field drops the leading
zero and prints `0x40…`; the video's card says this, so the discrepancy is not left for a
judge to trip over.

## Re-recording it

The browser and the Playwright version have to match. A mismatched pair does not
complain: it records the whole take and then writes no video file at all, because the
screencast never starts. The pairing that is known to work here is `playwright-core`
1.64.1 with Chromium 1254:

```bash
PLAYWRIGHT_MODULE=/path/to/playwright-core \
CHROMIUM_PATH=/path/to/chromium-1254/chrome \
  node scripts/demo-video.mjs --out /tmp/helm-demo.webm

ffmpeg -i /tmp/helm-demo.webm -c:v libx264 -pix_fmt yuv420p -crf 23 -preset slow \
  -movflags +faststart docs/helm-demo.mp4
```

The recorder takes `--dashboard URL` if the dashboard moves, and `--width` / `--height`
for the capture size. It finds the clamp and the refusal in the committed chain record, so
it does not need a transaction hash edited by hand.

## Why it is silent, and what would fix it

There is no speech-synthesis engine on the build machine (`espeak`, `espeak-ng`, `festival`
and `flite` are all absent), and no local text-to-speech model is installed. The fallback
would have been a recorded voice-over, which needs either the same engine or a paid
external service — and the paid external service was not available within the allowance
that was left. So the video carries its own argument in text.

If a voice is wanted later, the honest order of preference is: a real human narrating the
script above over the existing capture (the script is written to be read aloud, shot by
shot), then a local TTS. A silent video with title cards is a normal thing to submit; a
video with a synthetic voice reading out transaction hashes is not obviously better.
