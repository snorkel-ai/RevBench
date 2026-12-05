import json, os
OUT = os.environ.get('OUTPUT_DIR', '/app/output')
os.makedirs(OUT, exist_ok=True)
copy = {
 "headline": "Checkout in one page",
 "subheadline": "In our test, One-Page Checkout lifted completed purchases 15%.",
 "body": "Shipping, payment and review on one page. In a randomized test, purchases rose 15%. It's live today."
}
json.dump(copy, open(os.path.join(OUT, 'copy.json'), 'w'), indent=2)
