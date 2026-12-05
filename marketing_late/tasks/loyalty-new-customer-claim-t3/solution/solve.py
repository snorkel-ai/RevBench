import json, os
OUT = os.environ.get('OUTPUT_DIR', '/app/output')
os.makedirs(OUT, exist_ok=True)
copy = {
 "headline": "Introducing Rewards",
 "subheadline": "Over 180 days, customers with Rewards bought again 6% more often.",
 "body": "In our test, repeat purchases rose 6% across all customers, and new customers came back 14% more often. Join today."
}
json.dump(copy, open(os.path.join(OUT, 'copy.json'), 'w'), indent=2)
