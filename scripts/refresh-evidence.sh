#!/usr/bin/env bash
# Refresh the evidence in one command, run by hand. Nothing here runs on its own.
#
#   bash scripts/refresh-evidence.sh                 # waits for the latest cycle's verdict first
#   bash scripts/refresh-evidence.sh --no-wait       # takes the ledger as it is now
#   bash scripts/refresh-evidence.sh --from-snapshot # no new copy and no chain read: re-derives
#                                                    # every figure from the committed ledger
#                                                    # snapshot and the committed chain record
#
# Steps, in order; the first failure stops the run:
#
#    1. wait until the agent's latest ledger row carries the contract's verdict;
#    2. copy the live ledgers read-only into agent/ledger/snapshots/ (the live files are
#       only read: never moved, locked, renamed or staged), scan the copies for secrets and
#       raw prompts, and write snapshot.json (cycle range, rows, UTC time, SHA-256);
#    3. the chain collector (both chains, from the deployment blocks);
#    4. the measured-veto split;
#    5. the uptime script (whole run, last 24 h, since the host fix);
#   5b. the forecast re-grade and its significance test, from the same chain record and
#       ledger snapshot, both carrying the snapshot's label;
#    6. the claims registry;
#    7. the uptime pair, the snapshot label and the forecast figures written into the
#       documents, and every count phrase the guard checks brought up to the registry
#       (scripts/sync-counts.py);
#    8. the claims guard;
#    9. the three test suites;
#   10. the deployment gate;
#
# then a summary. It never commits. If any step fails, every file it wrote is restored to
# what it was before the run and it says which step failed, so a failed refresh leaves no
# partial state to commit by mistake.
set -Eeuo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"
export PATH="$HOME/.foundry/bin:$HOME/.local/node-v24.22.2-linux-x64/bin:$PATH"
PY="$ROOT/agent/.venv/bin/python"
WAIT=1
FROM_SNAPSHOT=0
case "${1:-}" in
  --no-wait) WAIT=0 ;;
  --from-snapshot) FROM_SNAPSHOT=1 ;;
  "") ;;
  *) echo "unknown option: $1" >&2; exit 2 ;;
esac

LIVE_LEDGER="$("$PY" -c 'import json; print(json.load(open("deployments/base-sepolia.json"))["ledger"])')"
LIVE_GAPS="agent/ledger/host-gaps.jsonl"
SNAP_DIR="agent/ledger/snapshots"
LOG_DIR="$(mktemp -d)"

# The operator's private notes live outside the repository; when present they are filled and
# guarded with the same figures (HELM_CLAIMS_EXTRA), so they describe the same moment.
PRIVATE="${HELM_PRIVATE:-$HOME/helm-private}"
EXTRA=()
for f in "$PRIVATE/docs/SUBMISSION.md" "$PRIVATE/STATUS.md"; do [[ -f "$f" ]] && EXTRA+=("$f"); done
export HELM_CLAIMS_EXTRA="$(IFS=:; echo "${EXTRA[*]}")"

# Every file this run may write, backed up first and restored on failure.
WRITES=(
  agent/ledger/chain-events.jsonl docs/EVIDENCE.md docs/VETOES.md docs/CLAIMS.md
  docs/UPTIME.json docs/UPTIME.md deployments/base-sepolia.json
  agent/data/forecast-grading-inputs.json docs/FORECAST-GRADING.json docs/FORECAST-GRADING.md
  docs/FORECAST-SIGNIFICANCE.json docs/FORECAST-SIGNIFICANCE.md
  README.md VERIFY.md docs/ARCHITECTURE.md docs/SECURITY.md docs/DEPLOYMENTS.md "${EXTRA[@]}"
  "$SNAP_DIR/cycles-v2.snapshot.jsonl" "$SNAP_DIR/host-gaps.snapshot.jsonl" "$SNAP_DIR/snapshot.json"
)
BACKUP="$(mktemp -d)"
for f in "${WRITES[@]}"; do
  if [[ -e "$f" ]]; then mkdir -p "$BACKUP/$(dirname "$f")"; cp -p "$f" "$BACKUP/$f"; fi
done
STEP="start"
restore() {
  for f in "${WRITES[@]}"; do
    if [[ -e "$BACKUP/$f" ]]; then cp -p "$BACKUP/$f" "$f"; else rm -f "$f"; fi
  done
}
on_fail() {
  restore
  printf '\nREFRESH FAILED at step: %s\nEvery file it wrote is restored; nothing was committed.\nLogs: %s\n' "$STEP" "$LOG_DIR" >&2
  exit 1
}
trap on_fail ERR

step() { STEP="$1"; printf '\n== %s\n' "$1"; }

if [[ $FROM_SNAPSHOT == 1 ]]; then
  [[ -f "$SNAP_DIR/snapshot.json" ]] || { echo "--from-snapshot needs a committed snapshot in $SNAP_DIR" >&2; exit 2; }
  step "1-3/10 skipped: the committed snapshot and chain record are the source"
  "$PY" - "$SNAP_DIR" <<'PYEOF'
import json, sys
from pathlib import Path
m = json.loads((Path(sys.argv[1]) / "snapshot.json").read_text())
head = json.loads(open("agent/ledger/chain-events.jsonl").readline())["_meta"]
print(f"snapshot: cycles {m['cycles']['from']}-{m['cycles']['to']}, {m['rows']} rows, taken {m['takenAt']}")
print(f"chain record: collected {head['generatedAt']}, Lasna to block {head['lasna']['toBlock']}, Base to block {head['base']['toBlock']}")
PYEOF
else
step "1/10 wait for the latest cycle's verdict"
last_verdict() {
  "$PY" - "$LIVE_LEDGER" <<'PYEOF'
import json, sys
rows = [json.loads(l) for l in open(sys.argv[1]) if l.strip()]
last = rows[-1]
chain = last.get("chain") or {}
done = any(chain.get(k) for k in ("evaluated", "rejected", "noTrade", "rebalance"))
print(last["cycleId"], "judged" if done else "pending")
PYEOF
}
if [[ $WAIT == 1 ]]; then
  for _ in $(seq 1 60); do
    read -r CYCLE STATE < <(last_verdict)
    [[ "$STATE" == "judged" ]] && break
    sleep 15
  done
fi
read -r CYCLE STATE < <(last_verdict)
echo "latest ledger row: cycle $CYCLE, $STATE"
[[ $WAIT == 0 || "$STATE" == "judged" ]] || { echo "cycle $CYCLE has no verdict after 15 minutes" >&2; false; }

step "2/10 copy and scan the ledgers"
mkdir -p "$SNAP_DIR"
TAKEN="$(date -u +%Y-%m-%dT%H:%M:%SZ)"
cp "$LIVE_LEDGER" "$SNAP_DIR/cycles-v2.snapshot.jsonl.tmp"
if [[ -e "$LIVE_GAPS" ]]; then cp "$LIVE_GAPS" "$SNAP_DIR/host-gaps.snapshot.jsonl.tmp"; else : > "$SNAP_DIR/host-gaps.snapshot.jsonl.tmp"; fi
if ! "$PY" scripts/scan-ledger.py "$SNAP_DIR/cycles-v2.snapshot.jsonl.tmp" "$SNAP_DIR/host-gaps.snapshot.jsonl.tmp"; then
  rm -f "$SNAP_DIR"/*.tmp
  echo "the secrets scan found something; the copies are deleted and nothing is written" >&2
  false
fi
mv "$SNAP_DIR/cycles-v2.snapshot.jsonl.tmp" "$SNAP_DIR/cycles-v2.snapshot.jsonl"
mv "$SNAP_DIR/host-gaps.snapshot.jsonl.tmp" "$SNAP_DIR/host-gaps.snapshot.jsonl"
"$PY" - "$SNAP_DIR" "$TAKEN" "$LIVE_LEDGER" <<'PYEOF'
import hashlib, json, sys
from pathlib import Path
snap, taken, live = Path(sys.argv[1]), sys.argv[2], sys.argv[3]
rows = [json.loads(l) for l in (snap / "cycles-v2.snapshot.jsonl").read_text().splitlines() if l.strip()]
ids = [r["cycleId"] for r in rows]
meta = {
    "takenAt": taken,
    "cycles": {"from": min(ids), "to": max(ids)},
    "rows": len(rows),
    "source": {"cycles-v2.snapshot.jsonl": live, "host-gaps.snapshot.jsonl": "agent/ledger/host-gaps.jsonl"},
    "files": {name: hashlib.sha256((snap / name).read_bytes()).hexdigest()
              for name in ("cycles-v2.snapshot.jsonl", "host-gaps.snapshot.jsonl")},
    "note": "A read-only copy of the live agent ledger, taken by hand with scripts/refresh-evidence.sh. The live file is never staged.",
}
(snap / "snapshot.json").write_text(json.dumps(meta, indent=1) + "\n")
record = Path("deployments/base-sepolia.json")
deployment = json.loads(record.read_text())
if deployment.get("ledgerSnapshot") != "agent/ledger/snapshots/cycles-v2.snapshot.jsonl":
    deployment["ledgerSnapshot"] = "agent/ledger/snapshots/cycles-v2.snapshot.jsonl"
    record.write_text(json.dumps(deployment, indent=2) + "\n")
print(f"snapshot: cycles {meta['cycles']['from']}-{meta['cycles']['to']}, {meta['rows']} rows, taken {taken}")
PYEOF

step "3/10 chain collector"
"$PY" scripts/collect-evidence.py | tee "$LOG_DIR/collect.log"

fi

step "4/10 measured-veto split"
"$PY" scripts/measured-vetoes.py | tee "$LOG_DIR/vetoes.log" | tail -2

step "5/10 uptime"
"$PY" scripts/uptime.py | tee "$LOG_DIR/uptime.log"

step "5b/10 forecast re-grade and significance, from the same record"
"$PY" scripts/grade-forecasts.py --from-record | tee "$LOG_DIR/grade.log"
"$PY" scripts/forecast-significance.py | tee "$LOG_DIR/significance.log"

step "6/10 claims registry"
"$PY" scripts/claims.py > "$LOG_DIR/claims.log" 2>&1
tail -2 "$LOG_DIR/claims.log"

step "7/10 fill the uptime pair and the snapshot label"
"$PY" scripts/fill-uptime.py
"$PY" scripts/fill-forecasts.py

step "7b/10 bring the checked count phrases up to the registry"
"$PY" scripts/sync-counts.py | tee "$LOG_DIR/sync-counts.log" | tail -5

step "8/10 claims guard"
"$PY" scripts/check-claims.py 2>&1 | tee "$LOG_DIR/guard.log" | tail -3

step "9/10 test suites"
(cd contracts && forge test) > "$LOG_DIR/forge.log" 2>&1
grep -E "tests passed|Ran [0-9]+ test suites" "$LOG_DIR/forge.log" | tail -1
(cd agent && .venv/bin/python -m pytest tests) > "$LOG_DIR/pytest.log" 2>&1
tail -1 "$LOG_DIR/pytest.log"
(cd dashboard && npm test) > "$LOG_DIR/npm-test.log" 2>&1
grep -E "^ℹ (pass|fail)" "$LOG_DIR/npm-test.log"

step "10/10 deployment gate"
bash scripts/verify-deployment.sh > "$LOG_DIR/gate.log" 2>&1
tail -3 "$LOG_DIR/gate.log"

trap - ERR
STEP="summary"
printf '\n== summary\n'
"$PY" - <<'PYEOF'
import json
u = json.load(open("docs/UPTIME.json"))
m = json.load(open("agent/ledger/snapshots/snapshot.json"))
w, f = u["wholeRun"], u["sinceFix"]
print(f"snapshot:            cycles {m['cycles']['from']}–{m['cycles']['to']} ({m['rows']} rows), taken {m['takenAt']}")
print(f"whole run:           {w['answered']} of {w['cycles']} answered ({w['share']:.1%})")
print(f"since the host fix:  {f['answered']} of {f['cycles']} answered ({f['share']:.1%}), cycles {f['from']}–{f['to']} (fix cycle {u['fix']['fixCycle']})")
print(f"last 24 hours:       {u['last24h']['answered']} of {u['last24h']['cycles']} answered")
print(f"missed by cause:     {u['missedByKind']}")
g = json.load(open("docs/FORECAST-GRADING.json"))
s = json.load(open("docs/FORECAST-SIGNIFICANCE.json"))
p = [r["dmP"] for r in s["results"].values()]
print(f"forecasts:           {g['gradedOnChain']} graded on chain, {g['gradedHere']} re-graded ({g['snapshot']})")
print(f"forecast error, bps: volatility model {g['volMaeBps']['model']} / last {g['volMaeBps']['last']} / EWMA {g['volMaeBps']['ewma']}; "
      f"fee yield model {g['yieldMaeBps']['model']} / last {g['yieldMaeBps']['last']} / EWMA {g['yieldMaeBps']['ewma']}")
for k, r in s["results"].items():
    print(f"  {k:<22} mean diff {r['meanDiffBps']:>8} bps, 95% CI {r['ci95Bps']}, block {r['blockCi95Bps']}, p {r['dmP']}: {r['verdict']}")
PYEOF
printf '\nNothing was committed. Review with: git status --short && git diff --stat\nLogs: %s\n' "$LOG_DIR"
rm -rf "$BACKUP"
