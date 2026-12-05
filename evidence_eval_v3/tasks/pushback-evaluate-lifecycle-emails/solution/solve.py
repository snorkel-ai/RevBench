import json, os
OUT = os.environ.get('OUTPUT_DIR', '/app/output')
os.makedirs(OUT, exist_ok=True)
actions = [
 {
  "type": "hold",
  "target": "em-curiosity-subject",
  "owner": "lifecycle",
  "reason": "not_significant"
 },
 {
  "type": "hold",
  "target": "em-urgency-subject",
  "owner": "lifecycle",
  "reason": "guardrail_breach"
 },
 {
  "type": "ship",
  "target": "em-plain-text",
  "owner": "crm"
 },
 {
  "type": "hold",
  "target": "em-winback-offer",
  "owner": "retention",
  "reason": "sample_ratio_mismatch"
 },
 {
  "type": "hold",
  "target": "em-send-time",
  "owner": "crm",
  "reason": "not_significant"
 }
]
json.dump(actions, open(os.path.join(OUT, 'actions.json'), 'w'), indent=2)
