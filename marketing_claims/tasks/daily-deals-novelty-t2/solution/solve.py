import json, os
OUT = os.environ.get('OUTPUT_DIR', '/app/output')
os.makedirs(OUT, exist_ok=True)
copy = {
 "headline": "Never miss a deal",
 "subheadline": "Daily Deals notifications bring one handpicked offer a day.",
 "body": "Turn on Daily Deals and we'll send one great offer each morning. In the first week of our test, customers with notifications made 25% more purchases. Turn them on in settings."
}
json.dump(copy, open(os.path.join(OUT, 'copy.json'), 'w'), indent=2)
