#!/usr/bin/env bash
# Run the evidence-reasoning cases on the Modal-hosted model, then grade them.
# Usage (from the repo root):  bash evidence_eval_v2_unguided/run_evidence_muse.sh [run-name]
set -euo pipefail
cd "$(dirname "$0")/.."

export LLM_BASE_URL="${LLM_BASE_URL:-https://shourya242--ep-eval-hack-server.us-west.modal.direct/v1}"
if [ -z "${LLM_API_KEY:-}" ]; then
  read -r -s -p "Paste the Modal token (wk-...ws-..., hidden), then Enter: " LLM_API_KEY
  echo
fi
export LLM_API_KEY
RUN="${1:-evidence-v2u-muse-01}"

echo "Waiting for the endpoint (a cold Modal container can take a few minutes)..."
MODELS=""
for i in $(seq 1 20); do
  if MODELS="$(python3 evidence_eval_v2_unguided/run_evidence.py --list-models 2>/tmp/evidence_models.err)"; then break; fi
  echo "  attempt $i: $(grep -o 'HTTP Error.*' /tmp/evidence_models.err | tail -1)"
  sleep 15
done
[ -n "$MODELS" ] || { echo "Endpoint still unavailable after 5 minutes. Ask whoever deployed it to check the Modal app."; exit 1; }
echo "Models served:"
echo "$MODELS"
MODEL="${MODEL:-$(echo "$MODELS" | head -n 1)}"
[ -n "$MODEL" ] || { echo "No model listed by the endpoint."; exit 1; }
echo "Using model: $MODEL"

python3 evidence_eval_v2_unguided/run_evidence.py --model "$MODEL" --out "runs/$RUN"
python3 evidence_eval_v2_unguided/grade_unguided.py "runs/$RUN" --guided runs/evidence-v2-muse-01 --report "reports/$RUN.json"
echo "Traces: runs/$RUN/traces.md"
