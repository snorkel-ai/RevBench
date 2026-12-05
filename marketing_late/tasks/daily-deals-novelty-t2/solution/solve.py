import json, os
OUT = os.environ.get('OUTPUT_DIR', '/app/output')
os.makedirs(OUT, exist_ok=True)
copy = {
 "headline": "One handpicked deal a day",
 "subheadline": "Turn on Daily Deals notifications.",
 "body": "We'll send one great offer each morning. Turn notifications on or off any time in settings."
}
json.dump(copy, open(os.path.join(OUT, 'copy.json'), 'w'), indent=2)
