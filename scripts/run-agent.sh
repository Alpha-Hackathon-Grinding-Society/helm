#!/usr/bin/env bash
# The supervisor that keeps the Helm agent alive for the whole evidence run.
#
# The agent posts one proposal per cycle and is the only thing that holds the vault's
# agent key, so it has to stay up while the chains collect the evidence. This script is
# the watchdog: it starts the agent, watches it, and starts it again if it dies.
#
# Two logs a judge can read:
#
#   agent/logs/agent.log      the agent's own output, one section per run
#   agent/logs/watchdog.log   every decision the supervisor made, with timestamps
#
# The supervisor refuses to start a second copy of itself: the lock file is held for as
# long as it runs, so two agents can never post two proposals for the same cycle.
#
# Usage: scripts/run-agent.sh [extra arguments for helm_agent.cli]
set -uo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
LOG_DIR="$ROOT/agent/logs"
AGENT_LOG="$LOG_DIR/agent.log"
WATCHDOG_LOG="$LOG_DIR/watchdog.log"
PID_FILE="$LOG_DIR/agent.pid"
LOCK_FILE="$LOG_DIR/agent.lock"
PYTHON="$ROOT/agent/.venv/bin/python"
# The deployment record names the agent's ledger, so the supervisor and the evidence
# generators cannot disagree about which file is the run's record. HELM_LEDGER overrides.
if [[ -n "${HELM_LEDGER:-}" ]]; then
  LEDGER="$HELM_LEDGER"
else
  LEDGER="$(python3 - "$ROOT/deployments/base-sepolia.json" <<'PY'
import json, sys
record = json.load(open(sys.argv[1]))
ledger = record.get("ledger")
if not ledger:
    raise SystemExit("the deployment record does not name its ledger")
print(ledger)
PY
)" || { printf 'cannot resolve the ledger path from the deployment record\n' >&2; exit 1; }
  [[ "$LEDGER" = /* ]] || LEDGER="$ROOT/$LEDGER"
fi
RESTART_DELAY="${RESTART_DELAY:-10}"

mkdir -p "$LOG_DIR"

exec 9>"$LOCK_FILE"
if ! flock -n 9; then
  printf 'another supervisor already holds %s\n' "$LOCK_FILE" >&2
  exit 1
fi

note() { printf '%s %s\n' "$(date -u +%FT%TZ)" "$*" >> "$WATCHDOG_LOG"; }

note "supervisor started (pid $$), ledger $LEDGER, restart delay ${RESTART_DELAY}s"

while true; do
  started="$(date -u +%s)"
  printf '\n===== agent start %s =====\n' "$(date -u +%FT%TZ)" >> "$AGENT_LOG"
  (
    cd "$ROOT/agent" || exit 1
    exec "$PYTHON" -m helm_agent.cli --ledger "$LEDGER" "$@"
  ) >> "$AGENT_LOG" 2>&1 &
  child=$!
  printf '%s\n' "$child" > "$PID_FILE"
  note "agent started (pid $child)"

  wait "$child"
  code=$?
  ran="$(($(date -u +%s) - started))"
  note "agent exited (pid $child, code $code) after ${ran}s; restarting in ${RESTART_DELAY}s"
  sleep "$RESTART_DELAY"
done
