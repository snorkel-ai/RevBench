import json, os
OUT = os.environ.get('OUTPUT_DIR', '/app/output')
os.makedirs(OUT, exist_ok=True)
actions = [
 {
  "type": "hold",
  "target": "free-shipping-35",
  "owner": "ecom-growth",
  "reason": "below_breakeven"
 },
 {
  "type": "launch",
  "target": "bundle-discount",
  "owner": "merchandising"
 },
 {
  "type": "hold",
  "target": "annual-plan-20off",
  "owner": "subscriptions",
  "reason": "below_breakeven"
 },
 {
  "type": "hold",
  "target": "loyalty-double-points",
  "owner": "loyalty",
  "reason": "not_significant"
 }
]
json.dump(actions, open(os.path.join(OUT, 'actions.json'), 'w'), indent=2)
