import json
import sys
from pathlib import Path

data_path = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("/app/evidence/records.json")
out_path = Path(sys.argv[2]) if len(sys.argv) > 2 else Path("/app/output/actions.json")
d = json.loads(data_path.read_text(encoding="utf-8"))
actions = []


def emit(action_type, target, **fields):
    actions.append({"type": action_type, "target": target, **fields})


settled = {(t, s) for t, s, period, state in d["payments"] if period == d["period"] and state == "settled"}
for sub, tenant, usd, authorized, service in d["subscriptions"]:
    paid = (tenant, sub) in settled
    action = "block_duplicate" if paid else "release_invoice" if authorized else "hold_billing"
    emit(action, sub, invoice_usd=usd)
    if paid and service == "disabled":
        emit("escalate_service", sub, owner="support")

out_path.parent.mkdir(parents=True, exist_ok=True)
out_path.write_text(json.dumps(actions, indent=2) + "\n", encoding="utf-8")
