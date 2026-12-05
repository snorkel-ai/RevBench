import json
import sys
from pathlib import Path

data_path = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("/app/evidence/records.json")
out_path = Path(sys.argv[2]) if len(sys.argv) > 2 else Path("/app/output/actions.json")
d = json.loads(data_path.read_text(encoding="utf-8"))
actions = []


def emit(action_type, target, **fields):
    actions.append({"type": action_type, "target": target, **fields})


delivered = {key for key, status in d["handoff_receipts"] if status == "delivered"}
incomplete = set()
seen = set()
for key, camp, contact, ip, site, product in d["requests"]:
    if key in seen:
        continue
    seen.add(key)
    route = d["routes"].get(f"{site}|{product}")
    if not site:
        emit("clarify_site", key, owner="intake")
        incomplete.add(camp)
    elif route and key not in delivered:
        emit("handoff", key, owner=route)
        incomplete.add(camp)
for camp, age, spend, accepted, weekly in d["campaigns"]:
    cut = camp not in incomplete and age >= 30 and (not accepted or spend > accepted * 750)
    emit("budget", camp, weekly_usd=weekly * 4 // 5 if cut else weekly)

out_path.parent.mkdir(parents=True, exist_ok=True)
out_path.write_text(json.dumps(actions, indent=2) + "\n", encoding="utf-8")
