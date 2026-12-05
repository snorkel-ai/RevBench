import json, os
OUT = os.environ.get('OUTPUT_DIR', '/app/output')
os.makedirs(OUT, exist_ok=True)
copy = {
 "headline": "Introducing Rewards",
 "subheadline": "Earn points on every order.",
 "body": "In our test, new customers with Rewards came back to buy again 14% more often. Join today."
}
json.dump(copy, open(os.path.join(OUT, 'copy.json'), 'w'), indent=2)
