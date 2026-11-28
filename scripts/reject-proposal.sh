#!/usr/bin/env bash
# Post a proposal for a cycle that is already over, so the contract refuses it on chain.
#
#   scripts/reject-proposal.sh            # the cycle two behind the current one
#   scripts/reject-proposal.sh 4          # a specific spent cycle
#
# ## Why this exists
#
# A judge should be able to see every guard fire, not just the ones the happy path happens
# to trigger. The clamp fires on its own every time the model asks for more liquidity than
# the envelope allows, and the volatility exit fires on its own when the market moves. The
# rejection guard only fires when somebody posts a proposal that does not answer the open
# cycle, which never happens while the agent is behaving.
#
# So this script behaves badly on purpose: it posts a well-formed proposal for a cycle that
# has already been answered. The contract rejects it with `CYCLE_MISMATCH` and emits
# `ProposalRejected`. The proposal is real, the transaction is real, and the rejection is
# the contract's own decision. The action is recorded in `deployments/scenarios.json` as a
# scripted demonstration, because it is one.
#
# The agent key is the only key that may post, so this uses the agent key. It does not
# touch the live cycle: it posts for a cycle at least two behind the current one, which is
# either executed or expired, so the agent's own answer to the open cycle is unaffected.
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
export PATH="$PATH:/home/unify/.foundry/bin"

BASE_RPC="${BASE_RPC:-https://base-sepolia-rpc.publicnode.com}"
LASNA_RPC="${LASNA_RPC:-https://lasna-rpc.rnk.dev}"
KEYS="${HELM_KEYS:-$HOME/.helm/keys}/addresses.txt"
AGENT_KEY="$(grep '^AGENT_PRIVATE_KEY=' "$KEYS" | cut -d= -f2)"

read -r VAULT ENFORCER < <(python3 -c "
import json
d=json.load(open('$ROOT/deployments/base-sepolia.json'))
print(d['vault'], d['reactive']['address'])
")

CURRENT="$(cast call "$ENFORCER" "cycleId()(uint256)" --rpc-url "$LASNA_RPC" | awk '{print $1}')"
if [[ -n "${1:-}" ]]; then
  CYCLE="$1"
else
  CYCLE=$(( CURRENT - 2 ))
fi
if (( CYCLE < 1 )); then
  echo "cycle $CYCLE is not a spent cycle; the enforcer is at cycle $CURRENT" >&2
  exit 1
fi
if (( CYCLE >= CURRENT )); then
  echo "cycle $CYCLE is not spent yet (the enforcer is at cycle $CURRENT); pick one at least two behind" >&2
  exit 1
fi

say() { printf '\n\033[1m==> %s\033[0m\n' "$*"; }

say "posting a proposal for spent cycle $CYCLE (the enforcer is at $CURRENT)"
printf 'vault   : %s\n' "$VAULT"
printf 'proposal: lp 3000 bps, range 2000 bps, vol 500 bps, yield 400 bps\n'

OUT="$(cast send "$VAULT" "postProposal(uint256,uint256,uint256,uint256,uint256)" \
  "$CYCLE" 3000 2000 500 400 \
  --rpc-url "$BASE_RPC" --private-key "$AGENT_KEY" --legacy)"
TX="$(echo "$OUT" | grep -E '^transactionHash' | awk '{print $2}')"
STATUS="$(echo "$OUT" | grep -E '^status' | awk '{print $2}')"
if [[ "$STATUS" != "1" ]]; then
  echo "the vault refused to emit the proposal (status $STATUS)" >&2
  exit 1
fi
BLOCK="$(cast receipt "$TX" blockNumber --rpc-url "$BASE_RPC")"
echo "posted  tx $TX block $BLOCK"

python3 "$ROOT/scripts/scenarios.py" add \
  --kind rejected_proposal \
  --cycle-id "$CYCLE" \
  --base-tx "$TX" \
  --base-block "$BLOCK" \
  --note "A well-formed proposal for spent cycle $CYCLE, posted on purpose so the contract's rejection guard is visible on chain. Not a failure of the agent." \
  > /dev/null

say "waiting for the enforcer to refuse it"
TOPIC="$(cast keccak 'ProposalRejected(uint256,uint8,address)')"
LINKED=0
for _ in $(seq 1 60); do
  sleep 3
  HEAD="$(cast block latest --rpc-url "$LASNA_RPC" --field number)"
  LOG="$(cast logs --from-block "$(( HEAD > 500 ? HEAD - 500 : 0 ))" --to-block "$HEAD" \
    --address "$ENFORCER" "$TOPIC" --rpc-url "$LASNA_RPC" 2>/dev/null || true)"
  if [[ -n "$LOG" ]]; then
    LASNA_TX="$(echo "$LOG" | grep -E 'transactionHash:' | tail -1 | awk '{print $2}')"
    LASNA_BLOCK="$(echo "$LOG" | grep -E 'blockNumber:' | tail -1 | awk '{print $2}' | tr -d ',')"
    python3 "$ROOT/scripts/scenarios.py" link \
      --base-tx "$TX" --lasna-tx "$LASNA_TX" --lasna-block "$LASNA_BLOCK" > /dev/null
    echo "refused tx $LASNA_TX block $LASNA_BLOCK"
    LINKED=1
    break
  fi
done

if [[ "$LINKED" != "1" ]]; then
  echo "the proposal was posted but no ProposalRejected log appeared within 180s" >&2
  echo "the scenario is recorded without its reaction; re-run 'scripts/scenarios.py link' once it lands" >&2
  exit 1
fi

say "recorded scenario"
python3 "$ROOT/scripts/scenarios.py" list
