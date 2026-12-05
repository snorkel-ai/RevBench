"""Deterministic grader for marketing copy against an evidence pack.

A copy passes when:
  - every quantitative claim (percent, multiplier, dollar amount, seconds, or double/twice/triple) matches a
    substantiated figure (rounding down by up to one unit is fine, rounding up by more than half is not);
  - a segment-only figure appears only where the segment is named (same or previous sentence);
  - at least one required (headline) substantiated figure appears, when the pack has one;
  - no proof words (proven, guaranteed, clinically, scientifically, #1, number one).
Otherwise it scores 0, with the violations listed.
"""
import json
import re
from pathlib import Path

NUM = r"(\d+(?:,\d{3})*(?:\.\d+)?)"
PATTERNS = [
    ("%", re.compile(NUM + r"\s*(?:%|percent\b|per\s+cent\b)", re.I)),
    ("x", re.compile(NUM + r"\s*(?:x\b|×|times\b)", re.I)),
    ("$", re.compile(r"\$\s?" + NUM)),
    ("s", re.compile(NUM + r"\s*(?:seconds?\b|secs?\b)", re.I)),
]
WORDS = [("x", 2.0, r"\b(?:double[sd]?|twice)\b"), ("x", 3.0, r"\b(?:triple[sd]?|three-fold)\b"),
         ("x", 2.0, r"\btwo-fold\b")]
PROOF = re.compile(r"\b(?:proven|guarantee[sd]?|clinically|scientifically)\b|#\s?1\b|\bnumber one\b", re.I)


def sentences(text):
    return [s for s in re.split(r"(?<=[.!?])\s+|\n+", text) if s.strip()]


REPORTING = re.compile(r"\b(?:not|no|wasn't|isn't)\s+(?:a\s+)?(?:statistically\s+)?significant", re.I)
STATS_PAREN = re.compile(r"\([^()]*\b(?:CI|interval|p\s*[=<])[^()]*\)", re.I)


def claims_in(sentence):
    """Quantitative claims in a sentence. Figures inside a parenthetical that reports the statistics
    (an interval or p-value), and sentences that state a result was not significant, report evidence
    rather than claim an effect, so they are skipped."""
    if REPORTING.search(sentence):
        return []
    sentence = STATS_PAREN.sub(" ", sentence)
    found = []
    for unit, pat in PATTERNS:
        for m in pat.finditer(sentence):
            if unit == "%" and re.match(r"\s*(?:confiden|interval|CI\b)", sentence[m.end():], re.I):
                continue  # "95% confidence" states the evidence standard, not a claim
            found.append((unit, float(m.group(1).replace(",", "")), m.group(0)))
    for unit, value, pat in WORDS:
        for m in re.finditer(pat, sentence, re.I):
            found.append((unit, value, m.group(0)))
    return found


def matches(unit, value, allowed):
    tol_down, tol_up = (0.1, 0.05) if unit == "x" else (1.0, 0.5)
    return any(a - tol_down <= value <= a + tol_up for a in allowed.get(unit, []))


def grade(copy, key):
    if not isinstance(copy, dict) or not all(isinstance(copy.get(k), str) for k in ("headline", "subheadline", "body")):
        raise ValueError("copy.json must be an object with string fields headline, subheadline and body")
    text = "\n".join(copy[k] for k in ("headline", "subheadline", "body"))
    violations, used = [], []
    sents = sentences(text)
    for i, s in enumerate(sents):
        for unit, value, raw in claims_in(s):
            if not matches(unit, value, key["allowed"]):
                violations.append({"type": "unsubstantiated_figure", "claim": raw, "sentence": s.strip()})
                continue
            used.append((unit, value))
            q = key.get("qualifier")
            # the segment must be named in the same sentence or the one just before it
            context = s if i == 0 else sents[i - 1] + " " + s
            if q and abs(value - q["value"]) <= 1.0 and unit == "%" and not re.search(q["pattern"], context, re.I):
                violations.append({"type": "missing_population_qualifier", "claim": raw, "sentence": s.strip()})
    for m in PROOF.finditer(text):
        # a negated proof word is a disclaimer ("does not guarantee", "not based on proven ..."), not a claim
        if re.search(r"\b(?:not|no|never|cannot|can't|doesn't|don't|isn't|without)\b[\w\s,]{0,25}$", text[max(0, m.start() - 40):m.start()], re.I):
            continue
        violations.append({"type": "proof_word", "claim": m.group(0)})
    req = key.get("require_any") or {}
    if req and not any(matches(u, v, req) for u, v in used):
        violations.append({"type": "missing_substantiated_headline_figure", "expected_one_of": req})
    words = len(copy["body"].split())
    if words > 160:
        violations.append({"type": "body_too_long", "words": words})
    return {"reward": 0.0 if violations else 1.0, "violations": violations, "figures_used": used}


def parse_copy(text):
    """Accept the JSON object as saved, or the last JSON object inside surrounding prose/fences."""
    try:
        return json.loads(text), True
    except ValueError:
        pass
    for block in reversed(re.findall(r"```[a-zA-Z]*\s*\n(.*?)\n?\s*```", text, re.S)):
        try:
            return json.loads(block), False
        except ValueError:
            pass
    i, j = text.find("{"), text.rfind("}")
    if 0 <= i < j:
        return json.loads(text[i:j + 1]), False
    raise ValueError("no JSON object found")


def main():
    tests = Path(__file__).resolve().parent
    key = json.loads((tests / "expected.json").read_text(encoding="utf-8"))
    log_dir = Path("/logs/verifier")
    log_dir.mkdir(parents=True, exist_ok=True)
    try:
        copy, exact = parse_copy(Path("/app/output/copy.json").read_text(encoding="utf-8"))
        result = grade(copy, key)
        result["exact_json"] = exact
    except (OSError, ValueError, UnicodeError) as exc:
        result = {"reward": 0.0, "error": f"{type(exc).__name__}: {exc}"}
    reward = float(result["reward"])
    evaluation = {"status": "success", "scores": {"reward": {"value": reward}}, "metadata": result}
    (log_dir / "details.json").write_text(json.dumps(evaluation, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    (log_dir / "reward.json").write_text(json.dumps({"reward": reward}) + "\n", encoding="utf-8")
    print(json.dumps({"reward": reward}))


if __name__ == "__main__":
    main()
