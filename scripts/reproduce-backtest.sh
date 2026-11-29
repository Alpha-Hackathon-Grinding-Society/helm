#!/usr/bin/env bash
# Reproduce the backtest from the pinned history snapshot.
#
# The agent keeps syncing the Base mainnet history in the background, so the file in
# `agent/data/` moves under the reader's feet. The backtest therefore runs against a
# snapshot pinned in git, and this script is the one command that reproduces the numbers
# the README quotes:
#
#   1. extract the snapshot from the commit that pinned it;
#   2. check its sha256 against the one the README quotes;
#   3. re-run the training and the backtest against it;
#   4. compare the fresh metrics with the committed ones, field by field, ignoring the
#      timestamp, and print the strategy table.
#
# The fresh artefacts go to a temporary directory by default, so running this does not
# dirty the working tree. Pass `--write-repo` to overwrite `agent/models/metrics.json` and
# `docs/BENCHMARK.md` instead. Either way the committed model weights are left alone: the
# retrained ones are written next to the history in the temporary directory.
#
# Usage: bash scripts/reproduce-backtest.sh [--write-repo]
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
PINNED_COMMIT="905be61"
PINNED_SHA256="95a990822282c84e2508c8d28e31daa0a6cdd579d4ae866b5c496e65f2920dfa"
PYTHON="$ROOT/agent/.venv/bin/python"

WRITE_REPO=0
for arg in "$@"; do
  case "$arg" in
    --write-repo) WRITE_REPO=1 ;;
    *) echo "unknown argument: $arg" >&2; exit 2 ;;
  esac
done

WORK="$(mktemp -d "${TMPDIR:-/tmp}/helm-backtest-XXXXXX")"
cleanup() { rm -rf "$WORK"; }
trap cleanup EXIT

cd "$ROOT"
git show "$PINNED_COMMIT:agent/data/base_eth_usdc_15m.jsonl" > "$WORK/history.jsonl"
git show "$PINNED_COMMIT:agent/data/base_eth_usdc_15m.jsonl.meta.json" \
  > "$WORK/history.jsonl.meta.json"

ACTUAL="$(sha256sum "$WORK/history.jsonl" | cut -d' ' -f1)"
if [ "$ACTUAL" != "$PINNED_SHA256" ]; then
  echo "the pinned snapshot does not match its sha256" >&2
  echo "  expected $PINNED_SHA256" >&2
  echo "  actual   $ACTUAL" >&2
  exit 1
fi
echo "pinned snapshot $PINNED_COMMIT, sha256 $ACTUAL"

if [ "$WRITE_REPO" = "1" ]; then
  METRICS_OUT="$ROOT/agent/models/metrics.json"
  BENCHMARK_OUT="$ROOT/docs/BENCHMARK.md"
else
  METRICS_OUT="$WORK/metrics.json"
  BENCHMARK_OUT="$WORK/BENCHMARK.md"
fi

cd "$ROOT/agent"
"$PYTHON" -m helm_agent.train \
  --history "$WORK/history.jsonl" \
  --min-trade-bps 1000 \
  --lp-min-bps 0 \
  --lp-max-bps 4000 \
  --model-out "$WORK/model.npz" \
  --metrics-out "$METRICS_OUT" \
  --benchmark-out "$BENCHMARK_OUT"

cd "$ROOT"
"$PYTHON" - "$METRICS_OUT" "$ROOT/agent/models/metrics.json" <<'PY'
import json
import sys

fresh_path, committed_path = sys.argv[1], sys.argv[2]


def comparable(path: str) -> dict:
    data = json.loads(open(path).read())
    # The timestamp is the only field that is expected to move between two runs of the
    # same code on the same data.
    data.pop("trainedAt", None)
    return data


fresh = comparable(fresh_path)
committed = comparable(committed_path)

if fresh == committed:
    print("\nreproduced: the fresh metrics match the committed metrics field for field")
else:
    differing = sorted(
        key
        for key in set(fresh) | set(committed)
        if fresh.get(key) != committed.get(key)
    )
    print("\nMISMATCH between the fresh run and the committed metrics:", file=sys.stderr)
    for key in differing:
        print(f"  {key}", file=sys.stderr)
    raise SystemExit(1)

print("\n| strategy | total return | max drawdown | trades |")
print("| --- | --- | --- | --- |")
for name, label in (
    ("model_contract", "Helm (model + contract rules)"),
    ("model", "Helm (model alone)"),
    ("best_rate_now", "best rate now"),
    ("static_50_50", "static 50/50"),
    ("all_lending", "all lending"),
    ("all_lp", "all LP"),
):
    result = fresh["strategies"][name]
    print(
        f"| {label} | {result['total_return'] * 100:.2f}% | "
        f"{result['max_drawdown'] * 100:.2f}% | {result['trades']} |"
    )
PY
