#!/usr/bin/env bash
# Helm vault setup on Base Sepolia: funding, market maker, agent gas, callback reserve.
#
# Reads deployments/base-sepolia.json, so it always works against the addresses of the most
# recent deployment. Safe to re-run: every step is idempotent or additive.
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
export PATH="$PATH:/home/unify/.foundry/bin"

BASE_RPC="${BASE_RPC:-https://base-sepolia-rpc.publicnode.com}"
KEYS="${HELM_KEYS:-$HOME/.helm/keys}/addresses.txt"
DEPLOYER_KEY="$(grep '^DEPLOYER_PRIVATE_KEY=' "$KEYS" | cut -d= -f2)"
DEPLOYER_ADDR="$(grep '^DEPLOYER_ADDRESS=' "$KEYS" | cut -d= -f2)"
AGENT_ADDR="$(grep '^AGENT_ADDRESS=' "$KEYS" | cut -d= -f2)"
CALLBACK_PROXY="0x476F44b11F5C942c58f4c8E3d0300E5710743585"

read -r TOKEN LP_POOL LENDING VAULT < <(python3 -c "
import json
d=json.load(open('$ROOT/deployments/base-sepolia.json'))
print(d['token'], d['lpPool'], d['lendingPool'], d['vault'])
")

VAULT_FUNDING="100000000000000000000000"   # 100,000 USD into the vault
MARKET_MAKER="10000000000000000000000000"  # 10,000,000 USD into the pool
REPLAY_FUNDS="50000000000000000000000"     # 50,000 USD for the replay's market-making swaps

# The vault pays the Reactive network for every callback it receives, and the payment comes
# out of the vault's own ETH. The charge was measured on the first v2 run: 2.04e-6 ETH for
# three cycles, about 0.7e-6 ETH per callback. The old 0.15 ETH reserve was two hundred
# times the measured need, and because the vault has no ETH withdrawal path, every one of
# those reserves was stranded on a chain the run had left behind. 0.005 ETH is about seven
# thousand callbacks: a month of cycles at this cadence, for a hundredth of the ETH.
VAULT_GAS="${VAULT_GAS:-0.005ether}"

# The agent posts one proposal per cycle. A proposal on Base Sepolia costs about 1.6e-7 ETH,
# so 0.02 ETH is a hundred thousand cycles of gas. Set AGENT_GAS=0 when the agent account is
# already funded: the step is skipped instead of sending a useless zero-value transaction.
AGENT_GAS="${AGENT_GAS:-0.02ether}"

say() { printf '\n\033[1m==> %s\033[0m\n' "$*"; }
tx() { cast send "$@" --rpc-url "$BASE_RPC" --private-key "$DEPLOYER_KEY" --legacy | grep -E "^(status|transactionHash)"; }

say "1. ETH reserve for the vault's callbacks on Base Sepolia"
# This comes first, on purpose. The callback proxy charges the *recipient* for every callback,
# and a vault that cannot pay the charge stops receiving callbacks altogether: the enforcer
# keeps asking, the vault never hears it, and the fund manager looks alive while doing
# nothing. The vault needs ETH in hand before the first callback can land.
tx "$VAULT" --value "$VAULT_GAS"

say "2. minting vault USD and approving the vault"
tx "$TOKEN" "mint(address,uint256)" "$DEPLOYER_ADDR" "$VAULT_FUNDING"
tx "$TOKEN" "approve(address,uint256)" "$VAULT" "$VAULT_FUNDING"

say "3. depositing the vault funding"
tx "$VAULT" "deposit(uint256)" "$VAULT_FUNDING"

say "3b. funding the lending interest buffer"
# The vault's lending leg earns 300 bps. The pool's cash is the depositors' principal, so the
# operator has to fund the interest it promises; otherwise a withdrawal that includes accrued
# interest reverts. 1% of principal covers many years at this rate.
INTEREST_BUFFER="1000000000000000000000"   # 1,000 USD
tx "$TOKEN" "mint(address,uint256)" "$DEPLOYER_ADDR" "$INTEREST_BUFFER"
tx "$TOKEN" "approve(address,uint256)" "$LENDING" "$INTEREST_BUFFER"
tx "$LENDING" "fundInterest(uint256)" "$INTEREST_BUFFER"

say "3c. announcing the lending rate to the enforcer"
# The mock's constructor sets the rate but emits nothing. The enforcer learns the rate from
# the `RateUpdated` event, so without this call its mirror stays zero and the economic veto
# compares the fee edge against nothing instead of against the lending rate. Re-announcing
# the current rate is idempotent: it emits the event and changes no state that matters.
LENDING_RATE_NOW="$(cast call "$LENDING" "rateBps()(uint256)" --rpc-url "$BASE_RPC" | awk '{print $1}')"
tx "$LENDING" "setRate(uint256)" "$LENDING_RATE_NOW"

say "4. minting market-maker USD and approving the pool"
tx "$TOKEN" "mint(address,uint256)" "$DEPLOYER_ADDR" "$MARKET_MAKER"
tx "$TOKEN" "approve(address,uint256)" "$LP_POOL" "$MARKET_MAKER"

say "5. seeding the pool with the market maker"
tx "$LP_POOL" "depositLiquidity(uint256,uint256,address)" "$MARKET_MAKER" "10000" "$DEPLOYER_ADDR"

say "6. funding the replay's swaps and approving the pool"
tx "$TOKEN" "mint(address,uint256)" "$DEPLOYER_ADDR" "$REPLAY_FUNDS"
tx "$TOKEN" "approve(address,uint256)" "$LP_POOL" "$REPLAY_FUNDS"

say "7. gas for the agent on Base Sepolia"
if [[ "$AGENT_GAS" != "0" && "$AGENT_GAS" != "0ether" ]]; then
  tx "$AGENT_ADDR" --value "$AGENT_GAS"
else
  echo "skipped: the agent account is already funded"
fi

say "8. settling any callback fee the proxy already charged"
# The proxy pulls this on its own once the vault holds ETH, but paying it explicitly means the
# next callback is never held up by a balance the proxy has not collected yet.
tx "$VAULT" "coverDebt()"

say "9. state"
printf 'vault total value  : '; cast call "$VAULT" "totalValueUsd()(uint256)" --rpc-url "$BASE_RPC"
printf 'vault lp share bps : '; cast call "$VAULT" "lpShareBps()(uint256)" --rpc-url "$BASE_RPC"
printf 'pool liquidity usd : '; cast call "$LP_POOL" "liquidityUsd()(uint256)" --rpc-url "$BASE_RPC"
printf 'vault ETH          : '; cast balance "$VAULT" --rpc-url "$BASE_RPC"
printf 'vault callback debt: '; cast call "$CALLBACK_PROXY" "debt(address)(uint256)" "$VAULT" --rpc-url "$BASE_RPC"
printf 'agent ETH          : '; cast balance "$AGENT_ADDR" --rpc-url "$BASE_RPC"
