import json, os
OUT = os.environ.get('OUTPUT_DIR', '/app/output')
os.makedirs(OUT, exist_ok=True)
copy = {
 "headline": "Checkout in one page",
 "subheadline": "Shipping, payment and review, all in one place.",
 "body": "We put the whole checkout on a single page so you can finish faster. It's live today."
}
json.dump(copy, open(os.path.join(OUT, 'copy.json'), 'w'), indent=2)
