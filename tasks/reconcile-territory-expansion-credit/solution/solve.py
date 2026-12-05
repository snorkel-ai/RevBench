import json
import sys
from pathlib import Path
from collections import Counter

data_path = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("/app/evidence/records.json")
out_path = Path(sys.argv[2]) if len(sys.argv) > 2 else Path("/app/output/actions.json")
d = json.loads(data_path.read_text(encoding="utf-8"))
actions = []


def emit(action_type, target, **fields):
    actions.append({"type": action_type, "target": target, **fields})


credits = Counter()
total = 0
for order, authority, local, amount, pool, status in d["orders"]:
    if status != "signed":
        continue
    total += amount
    emit("handoff", order, owner=local)
    national_share = pool // 2 if authority == "central" else 0
    credits[local] += pool - national_share
    credits[d["national_rep"]] += national_share
emit("book_total", d["quarter"], booked_usd=total)
for rep, amount in credits.items():
    if amount:
        emit("credit", rep, commission_usd=amount)

out_path.parent.mkdir(parents=True, exist_ok=True)
out_path.write_text(json.dumps(actions, indent=2) + "\n", encoding="utf-8")
