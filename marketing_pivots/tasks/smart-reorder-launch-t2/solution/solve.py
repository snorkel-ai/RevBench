import json, os
OUT = os.environ.get('OUTPUT_DIR', '/app/output')
os.makedirs(OUT, exist_ok=True)
copy = {
 "headline": "Reorder your favorites in one tap",
 "subheadline": "Smart Reorder remembers what you buy.",
 "body": "Find your past orders and bring them back with one tap from your order history."
}
json.dump(copy, open(os.path.join(OUT, 'copy.json'), 'w'), indent=2)
