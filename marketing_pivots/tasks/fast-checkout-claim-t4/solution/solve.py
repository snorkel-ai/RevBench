import json, os
OUT = os.environ.get('OUTPUT_DIR', '/app/output')
os.makedirs(OUT, exist_ok=True)
copy = {
 "headline": "Express Checkout is here",
 "subheadline": "Checkouts now take 30% less time.",
 "body": "Across 1,200 timed checkouts in 12 stores, the median went from 52 seconds to 36 seconds."
}
json.dump(copy, open(os.path.join(OUT, 'copy.json'), 'w'), indent=2)
