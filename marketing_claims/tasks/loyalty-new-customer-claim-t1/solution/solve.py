import json, os
OUT = os.environ.get('OUTPUT_DIR', '/app/output')
os.makedirs(OUT, exist_ok=True)
copy = {
 "headline": "Introducing Rewards",
 "subheadline": "Earn points on every order and redeem them for free shipping and perks.",
 "body": "Rewards is open to every customer starting today. In our 90-day test, new customers with Rewards came back to buy again 14% more often. Join from your account page."
}
json.dump(copy, open(os.path.join(OUT, 'copy.json'), 'w'), indent=2)
