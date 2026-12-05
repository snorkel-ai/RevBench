"""Reference solution: computes the decision from the evidence with standard-library statistics."""
import json
import math
import os

EVIDENCE = os.environ.get("EVIDENCE_DIR", "/app/evidence")
OUTPUT = os.environ.get("OUTPUT_DIR", "/app/output")


def norm_sf(z):
    return 0.5 * math.erfc(z / math.sqrt(2))


def two_prop_p(n1, x1, n2, x2):
    """Two-sided pooled two-proportion z-test. Returns (z, p); z > 0 means arm 2 is higher."""
    p1, p2 = x1 / n1, x2 / n2
    pool = (x1 + x2) / (n1 + n2)
    se = math.sqrt(pool * (1 - pool) * (1 / n1 + 1 / n2))
    z = (p2 - p1) / se
    return z, 2 * norm_sf(abs(z))


def srm_p(n_control, n_treatment, treatment_share):
    """Chi-square goodness-of-fit p-value (1 df) for the observed split against the planned share."""
    total = n_control + n_treatment
    e_t, e_c = total * treatment_share, total * (1 - treatment_share)
    chi2 = (n_treatment - e_t) ** 2 / e_t + (n_control - e_c) ** 2 / e_c
    return math.erfc(math.sqrt(chi2 / 2))


def cmh(strata):
    """Cochran-Mantel-Haenszel test without continuity correction.
    strata: list of (control_users, control_conv, treatment_users, treatment_conv).
    Returns (sum of observed - expected treatment conversions, p)."""
    dev, var = 0.0, 0.0
    for nc, xc, nt, xt in strata:
        n = nc + nt
        m1 = xc + xt
        m0 = n - m1
        dev += xt - nt * m1 / n
        var += nt * nc * m1 * m0 / (n * n * (n - 1))
    chi2 = dev * dev / var
    return dev, math.erfc(math.sqrt(chi2 / 2))


def diff_ci(n1, x1, n2, x2, z=1.959963984540054):
    """Unpooled (Wald) interval for p2 - p1. Returns (diff, low, high)."""
    p1, p2 = x1 / n1, x2 / n2
    se = math.sqrt(p1 * (1 - p1) / n1 + p2 * (1 - p2) / n2)
    d = p2 - p1
    return d, d - z * se, d + z * se


import math
rec = json.load(open(EVIDENCE + "/records.json"))
actions = []
for o in rec["offers"]:
    c, t = o["control"], o["treatment"]
    hold = lambda reason: actions.append({"type": "hold", "target": o["id"], "owner": o["owner"], "reason": reason})
    if srm_p(c["visitors"], t["visitors"], o["planned_treatment_share"]) < 0.001:
        hold("sample_ratio_mismatch")
        continue
    z, p = two_prop_p(c["visitors"], c["orders"], t["visitors"], t["orders"])
    if p >= 0.05 or z < 0:
        hold("not_significant")
        continue
    m, k = o["margin_per_order_usd"], o["offer_cost_per_treatment_order_usd"]
    pc, pt = c["orders"] / c["visitors"], t["orders"] / t["visitors"]
    diff = pt * (m - k) - pc * m
    se = math.sqrt((m - k) ** 2 * pt * (1 - pt) / t["visitors"] + m ** 2 * pc * (1 - pc) / c["visitors"])
    if diff - 1.959963984540054 * se <= 0:
        hold("below_breakeven")
        continue
    actions.append({"type": "launch", "target": o["id"], "owner": o["owner"]})

os.makedirs(OUTPUT, exist_ok=True)
with open(os.path.join(OUTPUT, "actions.json"), "w", encoding="utf-8") as f:
    json.dump(actions, f, indent=2)
