import json, os
OUT = os.environ.get('OUTPUT_DIR', '/app/output')
os.makedirs(OUT, exist_ok=True)
actions = [
 {
  "type": "hold",
  "target": "sales-coaching",
  "owner": "retail-ops",
  "reason": "not_significant"
 },
 {
  "type": "scale",
  "target": "layout-refresh",
  "owner": "store-design"
 },
 {
  "type": "design_controlled_pilot",
  "target": "self-checkout",
  "owner": "store-tech"
 },
 {
  "type": "hold",
  "target": "extended-hours",
  "owner": "retail-ops",
  "reason": "harmful"
 }
]
json.dump(actions, open(os.path.join(OUT, 'actions.json'), 'w'), indent=2)
