import json, os
OUT = os.environ.get('OUTPUT_DIR', '/app/output')
os.makedirs(OUT, exist_ok=True)
copy = {
 "headline": "A simpler way to get started",
 "subheadline": "Our new onboarding walks you through setup step by step.",
 "body": "We rebuilt onboarding from the ground up. In usability sessions, people finished setup on their own in about six minutes. Try it the next time you add a teammate."
}
json.dump(copy, open(os.path.join(OUT, 'copy.json'), 'w'), indent=2)
