import json
import sys
from pathlib import Path

data_path = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("/app/evidence/records.json")
out_path = Path(sys.argv[2]) if len(sys.argv) > 2 else Path("/app/output/actions.json")
d = json.loads(data_path.read_text(encoding="utf-8"))
actions = []


def emit(action_type, target, **fields):
    actions.append({"type": action_type, "target": target, **fields})


totals = {k: [0, 0] for k in [*d["campaigns"], "UNATTRIBUTED"]}
seen = set()
for deal, account, status, signed, usd in d["deals"]:
    if deal in seen or status != "won" or not signed.startswith("2026-11-"):
        continue
    seen.add(deal)
    history = [(day, tid, source) for tid, acct, day, source in d["touches"]
               if d["account_map"][acct] == d["account_map"][account] and day <= signed and source in d["campaigns"]]
    source = min(history)[2] if history else "UNATTRIBUTED"
    totals[source][0] += 1
    totals[source][1] += usd
for source, (count, usd) in totals.items():
    emit("report_bookings", source, deals=count, booked_usd=usd)

out_path.parent.mkdir(parents=True, exist_ok=True)
out_path.write_text(json.dumps(actions, indent=2) + "\n", encoding="utf-8")
