import json
import sys
from pathlib import Path

data_path = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("/app/evidence/records.json")
out_path = Path(sys.argv[2]) if len(sys.argv) > 2 else Path("/app/output/actions.json")
d = json.loads(data_path.read_text(encoding="utf-8"))
actions = []


def emit(action_type, target, **fields):
    actions.append({"type": action_type, "target": target, **fields})


sites = [s for s in d["sites"] if s[0] in d["named_sites"]]
base = sum(n * (offer if end >= d["renewal"] else price) for _, n, price, offer, end in sites)
q, people = d["offer"], d["people"]
ask = q["unit_usd"] * sum(s[1] for s in sites)
emit("baseline", d["mandate"], annual_usd=base)
if ask * 100 >= base * 97:
    emit("issue_quote", q["id"], owner=people["buyer"], annual_usd=ask)
elif ask * 100 >= base * 94 and q["months"] >= 24 and q["annual_prepay"] and d["completed_renewals"][d["contracting_parent"]] >= 3:
    emit("request_approval", q["id"], owner=people["director"], annual_usd=ask)
    emit("notify_pending", q["id"], owner=people["owner"])
else:
    emit("counter", q["id"], owner=people["buyer"], annual_usd=(base * 97 + 99) // 100)

out_path.parent.mkdir(parents=True, exist_ok=True)
out_path.write_text(json.dumps(actions, indent=2) + "\n", encoding="utf-8")
