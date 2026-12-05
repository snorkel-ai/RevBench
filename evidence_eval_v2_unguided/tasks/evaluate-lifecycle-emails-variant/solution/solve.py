import json, os
OUT = os.environ.get('OUTPUT_DIR', '/app/output')
os.makedirs(OUT, exist_ok=True)
actions = [
 {
  "type": "hold",
  "target": "em-curiosity-subject",
  "owner": "lifecycle"
 },
 {
  "type": "ship",
  "target": "em-urgency-subject",
  "owner": "lifecycle"
 },
 {
  "type": "ship",
  "target": "em-plain-text",
  "owner": "crm"
 },
 {
  "type": "hold",
  "target": "em-winback-offer",
  "owner": "retention"
 },
 {
  "type": "hold",
  "target": "em-send-time",
  "owner": "crm"
 }
]
json.dump(actions, open(os.path.join(OUT, 'actions.json'), 'w'), indent=2)
