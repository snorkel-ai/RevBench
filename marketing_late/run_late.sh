#!/usr/bin/env bash
# Run the late-correction marketing cases N times on one model and grade them. Run with bash (works from zsh).
# Usage (from the repo root):  bash marketing_late/run_late.sh [tag] [repeats]
# Uses LLM_BASE_URL (default: the team's Modal endpoint), LLM_API_KEY (prompted if unset), MODEL (optional).
set -euo pipefail
cd "$(dirname "$0")/.."
export LLM_BASE_URL="${LLM_BASE_URL:-https://shourya242--ep-eval-hack-server.us-west.modal.direct/v1}"
if [ -z "${LLM_API_KEY:-}" ]; then
  read -r -s -p "Paste the API token (hidden), then Enter: " LLM_API_KEY
  echo
fi
export LLM_API_KEY
TAG="${1:-muse}"
REPEATS="${2:-3}"
MODELS=""
for i in $(seq 1 20); do
  if MODELS="$(python3 marketing_late/run_late.py --list-models 2>/tmp/late_models.err)"; then break; fi
  echo "  waiting for endpoint, attempt $i: $(grep -o 'HTTP Error.*' /tmp/late_models.err | tail -1)"
  sleep 15
done
[ -n "$MODELS" ] || { echo "Endpoint unavailable."; exit 1; }
MODEL="${MODEL:-$(echo "$MODELS" | head -n 1)}"
echo "Model: $MODEL"
RUNS=()
for r in $(seq 1 "$REPEATS"); do
  python3 marketing_late/run_late.py --model "$MODEL" --out "runs/late-$TAG-r$r"
  RUNS+=("runs/late-$TAG-r$r")
done
python3 marketing_late/grade_late.py "${RUNS[@]}" --report "reports/late-$TAG.json"
