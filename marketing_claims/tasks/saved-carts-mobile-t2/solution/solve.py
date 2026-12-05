import json, os
OUT = os.environ.get('OUTPUT_DIR', '/app/output')
os.makedirs(OUT, exist_ok=True)
copy = {
 "headline": "Pick up where you left off",
 "subheadline": "Saved Carts keeps your cart on every device.",
 "body": "Start a cart on your phone and finish on your laptop. Beta users told us they love coming back to a cart that's ready to go. Update the app to try it."
}
json.dump(copy, open(os.path.join(OUT, 'copy.json'), 'w'), indent=2)
