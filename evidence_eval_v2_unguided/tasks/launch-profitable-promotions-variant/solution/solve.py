import json, os
OUT = os.environ.get('OUTPUT_DIR', '/app/output')
os.makedirs(OUT, exist_ok=True)
actions = [
 {
  "type": "launch",
  "target": "free-shipping-35",
  "owner": "ecom-growth"
 },
 {
  "type": "launch",
  "target": "bundle-discount",
  "owner": "merchandising"
 },
 {
  "type": "hold",
  "target": "annual-plan-20off",
  "owner": "subscriptions"
 },
 {
  "type": "hold",
  "target": "loyalty-double-points",
  "owner": "loyalty"
 }
]
json.dump(actions, open(os.path.join(OUT, 'actions.json'), 'w'), indent=2)
