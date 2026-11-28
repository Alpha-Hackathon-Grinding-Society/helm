#!/usr/bin/env bash
# Move the mock pool's price by a given number of basis points, in one transaction.
#
#   scripts/shock.sh 1800
#   scripts/shock.sh 18000 --wait-for-lp
#
# The mock pool publishes every price move as a `Swap`, and the Reactive contract on
# Lasna subscribes to those. A move bigger than the user's volatility exit level is what
# the contract's own autonomous exit is supposed to react to, without the model being
# asked and without the agent having any say in it.
#
# With --wait-for-lp the script first waits until the vault actually holds a liquidity
# position, so the exit has something to exit from. It gives up after the timeout.
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
export PATH="$PATH:/home/unify/.foundry/bin"

BASE_RPC="${BASE_RPC:-https://base-sepolia-rpc.publicnode.com}"
KEYS="${HELM_KEYS:-$HOME/.helm/keys}/addresses.txt"
DEPLOYER_KEY="$(grep '^DEPLOYER_PRIVATE_KEY=' "$KEYS" | cut -d= -f2)"

BPS="${1:-1800}"
WAIT_FOR_LP=0
WAIT_FOR_EXIT=0
TIMEOUT_SEC=300
for arg in "${@:2}"; do
  case "$arg" in
    --wait-for-lp) WAIT_FOR_LP=1 ;;
    --wait-for-exit) WAIT_FOR_EXIT=1 ;;
    --timeout=*) TIMEOUT_SEC="${arg#*=}" ;;
  esac
done

read -r POOL VAULT ENFORCER < <(python3 -c "
import json
d=json.load(open('$ROOT/deployments/base-sepolia.json'))
print(d['lpPool'], d['vault'], d['reactive']['address'])
")

if [[ "$WAIT_FOR_LP" == "1" ]]; then
  printf '\n\033[1m==> waiting for the vault to hold a liquidity position\033[0m\n'
  waited=0
  while [[ "$waited" -lt "$TIMEOUT_SEC" ]]; do
    LP="$(cast call "$VAULT" "currentLpShareBps()(uint256)" --rpc-url "$BASE_RPC" | awk '{print $1}')"
    printf '\r    lp share %6s bps   (%ss elapsed)' "$LP" "$waited"
    if [[ "$LP" -gt 0 ]]; then
      printf '\n'
      break
    fi
    sleep 3
    waited=$((waited + 3))
  done
  if [[ "${LP:-0}" -eq 0 ]]; then
    printf '\nthe vault never took a liquidity position; the shock would have nothing to exit from\n' >&2
    exit 1
  fi
fi

CURRENT="$(cast call "$POOL" "priceE18()(uint256)" --rpc-url "$BASE_RPC" | awk '{print $1}')"
NEW="$(python3 -c "
current = int('$CURRENT')
bps = int('$BPS')
print(current * (10000 + bps) // 10000)
")"

printf '\n\033[1m==> shocking the mock market\033[0m\n'
printf 'pool        %s\n' "$POOL"
printf 'price       %s -> %s (%+d bps)\n' "$CURRENT" "$NEW" "$BPS"
printf 'this is a scripted move, not organic market data; it is recorded in deployments/scenarios.json\n'
OUT="$(cast send "$POOL" "setPrice(uint256)" "$NEW" --rpc-url "$BASE_RPC" --private-key "$DEPLOYER_KEY" --legacy)"
TX="$(echo "$OUT" | grep -E '^transactionHash' | awk '{print $2}')"
STATUS="$(echo "$OUT" | grep -E '^status' | awk '{print $2}')"
if [[ "$STATUS" != "1" ]]; then
  echo "the price move failed (status $STATUS)" >&2
  exit 1
fi
BLOCK="$(cast receipt "$TX" blockNumber --rpc-url "$BASE_RPC")"
echo "tx $TX block $BLOCK"

python3 "$ROOT/scripts/scenarios.py" add \
  --kind price_shock \
  --shock-bps "$BPS" \
  --base-tx "$TX" \
  --base-block "$BLOCK" \
  --note "A $BPS bps price move applied to the mock pool by the operator. The contract's reaction is real; the market move is not." \
  > /dev/null

if [[ "$WAIT_FOR_EXIT" == "1" ]]; then
  printf '\n\033[1m==> waiting for the contract to exit on its own\033[0m\n'
  BEFORE="$(cast call "$ENFORCER" "cycleId()(uint256)" --rpc-url "$LASNA_RPC" | awk '{print $1}')"
  LINKED=0
  for _ in $(seq 1 60); do
    sleep 3
    NOW="$(cast call "$ENFORCER" "cycleId()(uint256)" --rpc-url "$LASNA_RPC" | awk '{print $1}')"
    if (( NOW > BEFORE )); then
      TOPIC="$(cast keccak 'AutonomousExit(uint256,uint256,uint256,uint256)')"
      HEAD="$(cast block latest --rpc-url "$LASNA_RPC" --field number)"
      LOG="$(cast logs --from-block "$(( HEAD > 500 ? HEAD - 500 : 0 ))" --to-block "$HEAD" \
        --address "$ENFORCER" "$TOPIC" --rpc-url "$LASNA_RPC" 2>/dev/null || true)"
      if [[ -n "$LOG" ]]; then
        LASNA_TX="$(echo "$LOG" | grep -E 'transactionHash:' | tail -1 | awk '{print $2}')"
        LASNA_BLOCK="$(echo "$LOG" | grep -E 'blockNumber:' | tail -1 | awk '{print $2}' | tr -d ',')"
        python3 "$ROOT/scripts/scenarios.py" link \
          --base-tx "$TX" --lasna-tx "$LASNA_TX" --lasna-block "$LASNA_BLOCK" > /dev/null
        echo "the contract exited by itself: tx $LASNA_TX block $LASNA_BLOCK"
        LINKED=1
      fi
      break
    fi
  done
  if [[ "$LINKED" != "1" ]]; then
    echo "no autonomous exit appeared within the timeout" >&2
    echo "the scenario is recorded without its reaction; link it once the exit lands" >&2
    exit 1
  fi
fi

printf '\n\033[1m==> recorded scenario\033[0m\n'
python3 "$ROOT/scripts/scenarios.py" list

