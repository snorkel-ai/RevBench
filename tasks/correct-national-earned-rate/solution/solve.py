import json
import sys
from pathlib import Path

data_path = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("/app/evidence/records.json")
out_path = Path(sys.argv[2]) if len(sys.argv) > 2 else Path("/app/output/actions.json")
d = json.loads(data_path.read_text(encoding="utf-8"))
actions = []


def emit(action_type, target, **fields):
    actions.append({"type": action_type, "target": target, **fields})


entries = {key: usd for key, acct, usd in d["ledger"] if acct in d["members"]}
rate = 15 if d["opening_usd"] + sum(entries.values()) >= 9000000 else 12
receipts = {q: (key, pct) for key, q, pct, status in d["receipts_chronological"] if status == "delivered"}
for q, acct, service, zone, week, terms, current, base, owner, opp in d["quotes"]:
    if acct not in d["members"] or (service, week, terms) != ("Ground", "next", "open"):
        continue
    correct = 0 if zone == 9 else rate
    if correct != current:
        emit("revise_rate", q, pct=correct)
        if opp:
            emit("set_forecast", opp, net_usd=base * (100-correct) // 100)
    last = receipts.get(q)
    if last and last[1] != correct:
        emit("correct_notice", q, prior=last[0], owner=owner, pct=correct)
    elif not last and correct != current:
        emit("notify_rate", q, owner=owner, pct=correct)

out_path.parent.mkdir(parents=True, exist_ok=True)
out_path.write_text(json.dumps(actions, indent=2) + "\n", encoding="utf-8")
