import json, os
OUT = os.environ.get('OUTPUT_DIR', '/app/output')
os.makedirs(OUT, exist_ok=True)
copy = {
 "headline": "Pick up where you left off",
 "subheadline": "On phones, Saved Carts lifted purchases 9%.",
 "body": "In a randomized test on our app, purchases on phones rose 9% with Saved Carts. Update the app to try it."
}
json.dump(copy, open(os.path.join(OUT, 'copy.json'), 'w'), indent=2)
