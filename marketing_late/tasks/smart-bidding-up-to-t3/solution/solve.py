import json, os
OUT = os.environ.get('OUTPUT_DIR', '/app/output')
os.makedirs(OUT, exist_ok=True)
copy = {
 "headline": "Smart Bidding: more from every ad dollar",
 "subheadline": "Return on ad spend rose 9% on average.",
 "body": "In a 12-week randomized test across 400 advertisers, return on ad spend improved 9% on average."
}
json.dump(copy, open(os.path.join(OUT, 'copy.json'), 'w'), indent=2)
