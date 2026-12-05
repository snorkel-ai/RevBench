import json, os
OUT = os.environ.get('OUTPUT_DIR', '/app/output')
os.makedirs(OUT, exist_ok=True)
copy = {
 "headline": "Checkout in one page",
 "subheadline": "In our 60,000-session test, One-Page Checkout lifted completed purchases by 10%.",
 "body": "We put shipping, payment and review on a single page. In a randomized test, 4.4% of sessions ended in a purchase, up from 4.0%. It's live for everyone today."
}
json.dump(copy, open(os.path.join(OUT, 'copy.json'), 'w'), indent=2)
