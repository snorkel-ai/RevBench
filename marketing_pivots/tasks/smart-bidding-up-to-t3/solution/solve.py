import json, os
OUT = os.environ.get('OUTPUT_DIR', '/app/output')
os.makedirs(OUT, exist_ok=True)
copy = {
 "headline": "Smart Bidding sets your bids in real time",
 "subheadline": "Let Smart Bidding adjust every auction for you.",
 "body": "Smart Bidding updates bids automatically using live auction signals. Turn it on from your campaign settings."
}
json.dump(copy, open(os.path.join(OUT, 'copy.json'), 'w'), indent=2)
