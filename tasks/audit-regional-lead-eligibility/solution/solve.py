import json
import sys
from pathlib import Path

data_path = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("/app/evidence/records.json")
out_path = Path(sys.argv[2]) if len(sys.argv) > 2 else Path("/app/output/actions.json")
d = json.loads(data_path.read_text(encoding="utf-8"))
actions = []


def emit(action_type, target, **fields):
    actions.append({"type": action_type, "target": target, **fields})


outside = set()
for lead, ip, hq, ads, site in d["leads"]:
    if site is None:
        emit("clarify_site", lead, owner="intake")
    elif site in d["service_map"]:
        emit("route", lead, owner=d["service_map"][site])
    else:
        emit("decline", lead, owner="intake")
        if ads == "NC":
            outside.add(lead)
if len(outside) >= 2:
    emit("review_geo", d["campaign"], owner="media-ops")

out_path.parent.mkdir(parents=True, exist_ok=True)
out_path.write_text(json.dumps(actions, indent=2) + "\n", encoding="utf-8")
