import json, os
OUT = os.environ.get('OUTPUT_DIR', '/app/output')
os.makedirs(OUT, exist_ok=True)
copy = {
 "headline": "Reorder your favorites in one tap",
 "subheadline": "In our 80,000-customer test, Smart Reorder lifted reorders by 10%.",
 "body": "Smart Reorder remembers what you buy and brings it back with one tap. When we tested it with customers, those who had it reordered 10% more often than those who didn't. Find it on your order history page today."
}
json.dump(copy, open(os.path.join(OUT, 'copy.json'), 'w'), indent=2)
