import json, os
OUT = os.environ.get('OUTPUT_DIR', '/app/output')
os.makedirs(OUT, exist_ok=True)
copy = {
 "headline": "Smart Bidding: more return from every ad dollar",
 "subheadline": "Across 400 advertisers, return on ad spend rose 12% on average.",
 "body": "Smart Bidding sets your bids in real time. In an 8-week randomized test across 400 accounts, return on ad spend improved 12% on average, and at least 4% with 95% confidence."
}
json.dump(copy, open(os.path.join(OUT, 'copy.json'), 'w'), indent=2)
