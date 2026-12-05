import json, os
OUT = os.environ.get('OUTPUT_DIR', '/app/output')
os.makedirs(OUT, exist_ok=True)
copy = {
 "headline": "Reorder your favorites in one tap",
 "subheadline": "Smart Reorder lifted reorders 13% in our 100,000-customer test.",
 "body": "Customers with Smart Reorder reordered 13% more often over six weeks. Find it on your order history page."
}
json.dump(copy, open(os.path.join(OUT, 'copy.json'), 'w'), indent=2)
