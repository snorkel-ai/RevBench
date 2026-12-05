import json, os
OUT = os.environ.get('OUTPUT_DIR', '/app/output')
os.makedirs(OUT, exist_ok=True)
actions = [
 {
  "type": "ship",
  "target": "exp-search-ranking",
  "owner": "search"
 },
 {
  "type": "ship",
  "target": "exp-cart-upsell",
  "owner": "checkout"
 },
 {
  "type": "ship",
  "target": "exp-review-snippets",
  "owner": "catalog"
 },
 {
  "type": "hold",
  "target": "exp-trust-badge",
  "owner": "checkout"
 },
 {
  "type": "hold",
  "target": "exp-mega-nav",
  "owner": "web-platform"
 }
]
json.dump(actions, open(os.path.join(OUT, 'actions.json'), 'w'), indent=2)
