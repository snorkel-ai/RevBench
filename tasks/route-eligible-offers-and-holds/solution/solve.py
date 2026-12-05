import json
import sys
from pathlib import Path

data_path = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("/app/evidence/records.json")
out_path = Path(sys.argv[2]) if len(sys.argv) > 2 else Path("/app/output/actions.json")
d = json.loads(data_path.read_text(encoding="utf-8"))
actions = []


def emit(action_type, target, **fields):
    actions.append({"type": action_type, "target": target, **fields})


delivered = {deal for deal, offer, status in d["receipts"] if offer == d["offer"] and status == "delivered"}
for deal, region, kind, seats, rate, pref, owner, message in d["deals"]:
    candidate = region == "NE" and kind == "new-site" and rate < 15
    eligible = candidate and seats is not None and seats > 200
    if candidate and seats is None:
        emit("verify_seats", deal, owner=owner)
    if eligible and deal not in delivered:
        emit("notify_owner", deal, owner=owner)
    if not eligible or pref == "hold":
        emit("cancel_send", message)

out_path.parent.mkdir(parents=True, exist_ok=True)
out_path.write_text(json.dumps(actions, indent=2) + "\n", encoding="utf-8")
