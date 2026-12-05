import json
import sys
from pathlib import Path

data_path = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("/app/evidence/records.json")
out_path = Path(sys.argv[2]) if len(sys.argv) > 2 else Path("/app/output/actions.json")
d = json.loads(data_path.read_text(encoding="utf-8"))
actions = []


def emit(action_type, target, **fields):
    actions.append({"type": action_type, "target": target, **fields})


for e in d["experiments"]:
    weeks = e["weeks"]
    if any(not complete for _, _, complete in weeks):
        emit("tracking_incident", e["id"], owner="analytics")
    elif all(4 * (paid + organic) <= 3 * e["baseline"] for paid, organic, _ in weeks):
        emit("restore", e["id"], owner=e["owner"], weekly_usd=e["prior_weekly"])

out_path.parent.mkdir(parents=True, exist_ok=True)
out_path.write_text(json.dumps(actions, indent=2) + "\n", encoding="utf-8")
