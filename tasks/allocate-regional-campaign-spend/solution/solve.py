import json
import sys
from pathlib import Path
from fractions import Fraction

data_path = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("/app/evidence/records.json")
out_path = Path(sys.argv[2]) if len(sys.argv) > 2 else Path("/app/output/actions.json")
d = json.loads(data_path.read_text(encoding="utf-8"))
actions = []


def emit(action_type, target, **fields):
    actions.append({"type": action_type, "target": target, **fields})


ranked = []
for c, owner, ops, age, complete, spend, fills, accepted, budget in d["campaigns"]:
    if not complete:
        emit("request_sync", c, owner=ops)
    elif age >= 30 and spend > 0 and accepted >= 10 and spend <= 750 * accepted:
        ranked.append((Fraction(spend, accepted), c, owner, budget))
if ranked:
    _, c, owner, budget = min(ranked)
    delta = min(budget // 5, d["reserve_usd"])
    if delta > 0:
        emit("increase_budget", c, owner=owner, delta_usd=delta)

out_path.parent.mkdir(parents=True, exist_ok=True)
out_path.write_text(json.dumps(actions, indent=2) + "\n", encoding="utf-8")
