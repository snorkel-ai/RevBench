#!/bin/bash
# Run the 15 blind-eval cases on the team's Modal-hosted model and grade them.
# Usage (from ~/revbench-fork):   bash blind_eval/run_muse.sh [run-name]
# It asks for the Modal token once (wk-ID.ws-SECRET). Nothing is saved to disk.
set -u
cd "$(dirname "$0")/.." || exit 1

export LLM_BASE_URL="https://shourya242--ep-eval-hack-server.us-west.modal.direct/v1"
RUN="${1:-muse-01}"

if [ -z "${LLM_API_KEY:-}" ] || [[ "$LLM_API_KEY" != wk-*.ws-* ]]; then
  read -r -s -p "Paste Modal token as wk-ID.ws-SECRET (hidden), then Enter: " LLM_API_KEY; echo
  export LLM_API_KEY
fi
if [[ "$LLM_API_KEY" != wk-*.ws-* ]]; then
  echo "That doesn't look like wk-...ws-... joined by a dot. Try again."; exit 1
fi

echo "Checking the endpoint..."
RESP=$(curl -s -m 90 -H "Authorization: Bearer $LLM_API_KEY" "$LLM_BASE_URL/models")
echo "Server says: $RESP"
MODEL=$(printf '%s' "$RESP" | python3 -c "import sys,json
try: print(json.load(sys.stdin)['data'][0]['id'])
except Exception: pass")
if [ -z "$MODEL" ]; then
  echo "No model available yet (endpoint not ready). Wait a minute and rerun: bash blind_eval/run_muse.sh $RUN"
  exit 1
fi

echo "Using model: $MODEL  ->  runs/$RUN"
python3 blind_eval/run_gateway.py blind_eval/RevBench-Agent-Inputs.zip --model "$MODEL" --out "runs/$RUN" || exit 1
python3 blind_eval/grade_run.py "runs/$RUN" --report "reports/$RUN.json"
