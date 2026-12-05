#!/usr/bin/env bash
# Guided once, unguided several times, then the comparison report. Works with zsh users: run with bash.
# Usage (from the repo root):  bash evidence_eval_v2_unguided/run_compare.sh [tag] [repeats]
#   tag      name for this batch, e.g. muse-b2 (default: muse-b2)
#   repeats  unguided repeats (default: 3)
# Uses LLM_BASE_URL (default: the team's Modal endpoint) and LLM_API_KEY (prompted if unset); MODEL is optional.
set -euo pipefail
cd "$(dirname "$0")/.."
export LLM_BASE_URL="${LLM_BASE_URL:-https://shourya242--ep-eval-hack-server.us-west.modal.direct/v1}"
if [ -z "${LLM_API_KEY:-}" ]; then
  read -r -s -p "Paste the API token (hidden), then Enter: " LLM_API_KEY
  echo
fi
export LLM_API_KEY
TAG="${1:-muse-b2}"
REPEATS="${2:-3}"

MODELS=""
for i in $(seq 1 20); do
  if MODELS="$(python3 evidence_eval_v2/run_evidence.py --list-models 2>/tmp/evidence_models.err)"; then break; fi
  echo "  waiting for endpoint, attempt $i: $(grep -o 'HTTP Error.*' /tmp/evidence_models.err | tail -1)"
  sleep 15
done
[ -n "$MODELS" ] || { echo "Endpoint unavailable."; exit 1; }
MODEL="${MODEL:-$(echo "$MODELS" | head -n 1)}"
echo "Model: $MODEL"

python3 evidence_eval_v2/run_evidence.py --model "$MODEL" --out "runs/evidence-v2-$TAG"
python3 evidence_eval_v2/grade_evidence.py "runs/evidence-v2-$TAG" --report "reports/evidence-v2-$TAG.json" >/dev/null
UNGUIDED=()
for r in $(seq 1 "$REPEATS"); do
  python3 evidence_eval_v2_unguided/run_evidence.py --model "$MODEL" --out "runs/evidence-v2u-$TAG-r$r"
  UNGUIDED+=("runs/evidence-v2u-$TAG-r$r")
done
python3 evidence_eval_v2_unguided/grade_unguided.py "${UNGUIDED[@]}" --guided "runs/evidence-v2-$TAG" \
  --report "reports/compare-$TAG.json"
