import json, os
OUT = os.environ.get('OUTPUT_DIR', '/app/output')
os.makedirs(OUT, exist_ok=True)
copy = {
 "headline": "One handpicked deal a day",
 "subheadline": "Turn on Daily Deals notifications.",
 "body": "In the first week of our test, customers with notifications made 20% more purchases. Turn them on in settings."
}
json.dump(copy, open(os.path.join(OUT, 'copy.json'), 'w'), indent=2)
