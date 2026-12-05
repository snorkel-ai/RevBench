import json, os
OUT = os.environ.get('OUTPUT_DIR', '/app/output')
os.makedirs(OUT, exist_ok=True)
copy = {
 "headline": "A simpler way to get started",
 "subheadline": "Customers on the new onboarding stayed 9% more at 60 days.",
 "body": "In a randomized test, 60-day retention rose 9% with the new onboarding. Try it when you add a teammate."
}
json.dump(copy, open(os.path.join(OUT, 'copy.json'), 'w'), indent=2)
