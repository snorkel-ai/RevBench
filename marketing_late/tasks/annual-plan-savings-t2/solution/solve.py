import json, os
OUT = os.environ.get('OUTPUT_DIR', '/app/output')
os.makedirs(OUT, exist_ok=True)
copy = {
 "headline": "Switch to annual and save $72 a year",
 "subheadline": "$276 a year instead of 12 payments of $29.",
 "body": "Annual is the same plan for $276 a year, $72 less than paying $29 a month."
}
json.dump(copy, open(os.path.join(OUT, 'copy.json'), 'w'), indent=2)
