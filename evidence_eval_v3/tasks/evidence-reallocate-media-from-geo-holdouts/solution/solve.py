import json, os
OUT = os.environ.get('OUTPUT_DIR', '/app/output')
os.makedirs(OUT, exist_ok=True)
actions = [
 {
  "type": "cut_budget",
  "target": "retargeting",
  "owner": "perf-media"
 },
 {
  "type": "increase_budget",
  "target": "connected-tv",
  "owner": "brand-media"
 },
 {
  "type": "increase_budget",
  "target": "paid-social",
  "owner": "perf-media"
 }
]
json.dump(actions, open(os.path.join(OUT, 'actions.json'), 'w'), indent=2)
