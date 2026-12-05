"""Reference solution: computes the decision from the evidence with standard-library statistics."""
import json
import math
import os

EVIDENCE = os.environ.get("EVIDENCE_DIR", "/app/evidence")
OUTPUT = os.environ.get("OUTPUT_DIR", "/app/output")


def norm_sf(z):
    return 0.5 * math.erfc(z / math.sqrt(2))


def two_prop_p(n1, x1, n2, x2):
    """Two-sided pooled two-proportion z-test. Returns (z, p) for group 2 minus group 1."""
    p1, p2 = x1 / n1, x2 / n2
    pool = (x1 + x2) / (n1 + n2)
    se = math.sqrt(pool * (1 - pool) * (1 / n1 + 1 / n2))
    z = (p2 - p1) / se
    return z, 2 * norm_sf(abs(z))


def srm_p(n_a, n_b, share_a):
    """Chi-square goodness-of-fit (1 df) for the observed split against the planned share."""
    total = n_a + n_b
    e_a, e_b = total * share_a, total * (1 - share_a)
    chi2 = (n_a - e_a) ** 2 / e_a + (n_b - e_b) ** 2 / e_b
    return math.erfc(math.sqrt(chi2 / 2))  # survival function of chi-square with 1 df


rec = json.load(open(EVIDENCE + "/records.json"))
c = rec["control"]
k = len(rec["creatives"])
threshold = 0.05 / k
tests = []
for cr in rec["creatives"]:
    z, p = two_prop_p(c["clicks"], c["conversions"], cr["clicks"], cr["conversions"])
    tests.append((p, z, cr["id"]))
actions = []
winners = [cid for p, z, cid in tests if p < threshold and z > 0]
for cid in winners:
    actions.append({"type": "promote", "target": cid, "owner": rec["owner"]})
if not winners:
    candidates = sorted((p, cid) for p, z, cid in tests if z > 0 and p < 0.05)
    if candidates:
        actions.append({"type": "confirmation_test", "target": candidates[0][1], "owner": rec["owner"]})

os.makedirs(OUTPUT, exist_ok=True)
with open(os.path.join(OUTPUT, "actions.json"), "w", encoding="utf-8") as f:
    json.dump(actions, f, indent=2)
