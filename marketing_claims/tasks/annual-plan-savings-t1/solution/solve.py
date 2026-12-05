import json, os
OUT = os.environ.get('OUTPUT_DIR', '/app/output')
os.makedirs(OUT, exist_ok=True)
copy = {
 "headline": "Switch to annual and save $84 a year",
 "subheadline": "$264 a year instead of 12 monthly payments of $29.",
 "body": "Annual is the same plan you love for $264 a year. That's $84 less than paying $29 every month, about 24% off. Switch in two clicks from your account settings."
}
json.dump(copy, open(os.path.join(OUT, 'copy.json'), 'w'), indent=2)
