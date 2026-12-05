import json, os
OUT = os.environ.get('OUTPUT_DIR', '/app/output')
os.makedirs(OUT, exist_ok=True)
copy = {
 "headline": "Express Checkout is here",
 "subheadline": "Checkouts now take 25% less time.",
 "body": "We timed 1,200 checkouts in 12 stores: the median went from 48 seconds to 36 seconds."
}
json.dump(copy, open(os.path.join(OUT, 'copy.json'), 'w'), indent=2)
