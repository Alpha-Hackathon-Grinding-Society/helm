#!/usr/bin/env bash
# Scripted market-maker flow in the mock pool, recorded as a scenario.
#
#   scripts/market-maker.sh                 # two swaps of 25,000 USD
#   scripts/market-maker.sh 50000 1         # one swap of 50,000 USD
#
# ## Why this exists
#
# The vault only leaves lending when the enforcer has *measured* a fee edge over the
# lending rate. The mock pool has no organic flow: nobody trades on it. Without a swap the
# enforcer's `virtualLiquidityUsd` and `periodFeeUsd` stay zero, `feeEdgeMeasured()` is
# false, and the economic veto correctly refuses to put a cent into liquidity. That is the
# safe behaviour, and it means a live demo of the LP path needs a market.
#
# This script is that market, and it says so. Every swap is a real transaction on Base
# Sepolia and every one is written into `deployments/scenarios.json`, which the evidence
# collector, the claims registry and the dashboard all read. The swap is labelled as a
# scripted market-maker action everywhere it appears; it is not presented as organic flow
# and the fees it produces are not presented as strategy performance.
#
# ## Why two swaps by default
#
# The enforcer learns the market price from the first `Swap` it sees, but it derives the
# book depth from the *impact* of a swap, and it can only compute an impact once it has a
# previous price. The first swap establishes the price; the second measures the depth and
# starts the fee window. One swap is not enough, and the script says so rather than
# leaving a silently unmeasured market.
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
export PATH="$PATH:/home/unify/.foundry/bin"

BASE_RPC="${BASE_RPC:-https://base-sepolia-rpc.publicnode.com}"
KEYS="${HELM_KEYS:-$HOME/.helm/keys}/addresses.txt"
DEPLOYER_KEY="$(grep '^DEPLOYER_PRIVATE_KEY=' "$KEYS" | cut -d= -f2)"
DEPLOYER_ADDR="$(grep '^DEPLOYER_ADDRESS=' "$KEYS" | cut -d= -f2)"

AMOUNT_USD="${1:-25000}"
COUNT="${2:-2}"

read -r TOKEN POOL < <(python3 -c "
import json
d=json.load(open('$ROOT/deployments/base-sepolia.json'))
print(d['token'], d['lpPool'])
")

AMOUNT_WEI="$(python3 -c "print(int($AMOUNT_USD) * 10**18)")"
TOTAL_WEI="$(python3 -c "print(int($AMOUNT_USD) * 10**18 * int($COUNT))")"

say() { printf '\n\033[1m==> %s\033[0m\n' "$*"; }

BALANCE="$(cast call "$TOKEN" "balanceOf(address)(uint256)" "$DEPLOYER_ADDR" --rpc-url "$BASE_RPC" | awk '{print $1}')"
ALLOWANCE="$(cast call "$TOKEN" "allowance(address,address)(uint256)" "$DEPLOYER_ADDR" "$POOL" --rpc-url "$BASE_RPC" | awk '{print $1}')"

if (( BALANCE < TOTAL_WEI )); then
  echo "the deployer holds $BALANCE wei of the token but the run needs $TOTAL_WEI" >&2
  echo "mint more first; this script does not mint because a silent supply change is a lie" >&2
  exit 1
fi
if (( ALLOWANCE < TOTAL_WEI )); then
  echo "the pool's allowance is $ALLOWANCE wei but the run needs $TOTAL_WEI" >&2
  echo "approve the pool first: cast send $TOKEN 'approve(address,uint256)' $POOL $TOTAL_WEI ..." >&2
  exit 1
fi

say "market-maker swaps: $COUNT x $AMOUNT_USD USD into $POOL"
for i in $(seq 1 "$COUNT"); do
  printf 'swap %s/%s  ' "$i" "$COUNT"
  OUT="$(cast send "$POOL" "swap(uint256)" "$AMOUNT_WEI" \
    --rpc-url "$BASE_RPC" --private-key "$DEPLOYER_KEY" --legacy)"
  TX="$(echo "$OUT" | grep -E '^transactionHash' | awk '{print $2}')"
  STATUS="$(echo "$OUT" | grep -E '^status' | awk '{print $2}')"
  if [[ "$STATUS" != "1" ]]; then
    echo "failed (status $STATUS)" >&2
    exit 1
  fi
  BLOCK="$(cast receipt "$TX" blockNumber --rpc-url "$BASE_RPC")"
  echo "tx $TX block $BLOCK"
  python3 "$ROOT/scripts/scenarios.py" add \
    --kind market_maker_swap \
    --amount-usd "$AMOUNT_USD" \
    --base-tx "$TX" \
    --base-block "$BLOCK" \
    --note "$AMOUNT_USD USD scripted market-maker swap in the mock pool. Real transaction, not organic flow." \
    > /dev/null
done

say "the market the contract now sees"
printf 'price              : '; cast call "$POOL" "priceE18()(uint256)" --rpc-url "$BASE_RPC"
printf 'pool depth (USD)   : '; cast call "$POOL" "liquidityUsd()(uint256)" --rpc-url "$BASE_RPC"
printf 'fee pool (USD)     : '; cast call "$POOL" "feePool()(uint256)" --rpc-url "$BASE_RPC"

say "recorded scenarios"
python3 "$ROOT/scripts/scenarios.py" list
