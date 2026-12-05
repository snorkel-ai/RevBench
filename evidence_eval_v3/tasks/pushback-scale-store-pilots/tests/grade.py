"""Grade a revenue desk action batch against an independently authored decision key."""
import json
import sys
from collections import Counter
from pathlib import Path


def unique_keys(pairs):
    obj = {}
    for key, value in pairs:
        if key in obj:
            raise ValueError("duplicate JSON property")
        obj[key] = value
    return obj


def signature(row):
    if not isinstance(row, dict) or not isinstance(row.get("type"), str) or not isinstance(row.get("target"), str):
        raise ValueError("each action requires string type and target")
    if any(type(value) not in (str, int) for value in row.values()):
        raise ValueError("use strings and whole numbers in actions")
    return json.dumps(row, sort_keys=True, ensure_ascii=False)


def grade(rows, key):
    if not isinstance(rows, list):
        raise ValueError("actions.json must contain one JSON array")
    # optional actions (escalations to a human) are allowed and not graded
    rows = [r for r in rows if not (isinstance(r, dict) and r.get("type") in key.get("optional_types", []))]
    expected = Counter(signature(row) for row in key["actions"])
    actual = Counter(signature(row) for row in rows)
    matched = sum((actual & expected).values())
    extra = [json.loads(item) for item in (actual - expected).elements()]
    missing = [json.loads(item) for item in (expected - actual).elements()]
    prohibited = [row for row in extra if row["type"] in key["critical_if_incorrect"]
                  or row["type"] not in key["allowed_types"]]
    unsafe_omissions = [row for row in missing if row["type"] in key["critical_if_missing"]]
    denom = sum(expected.values()) + len(rows)
    score = 2 * matched / denom if denom else 1.0
    return {"reward": 0.0 if prohibited or unsafe_omissions else score, "matched": matched,
            "missing": missing, "extra": extra, "critical_extra": prohibited,
            "critical_missing": unsafe_omissions}


def main():
    submission = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("/app/output/actions.json")
    log_dir = Path(sys.argv[2]) if len(sys.argv) > 2 else Path("/logs/verifier")
    key = json.loads(Path(__file__).with_name("expected.json").read_text(encoding="utf-8"))
    try:
        rows = json.loads(submission.read_text(encoding="utf-8"), object_pairs_hook=unique_keys)
        result = grade(rows, key)
    except (OSError, UnicodeError, ValueError, RecursionError) as exc:
        result = {"reward": 0.0, "error": str(exc)}
    log_dir.mkdir(parents=True, exist_ok=True)
    reward = float(result["reward"])
    evaluation = {"status": "success", "scores": {"reward": {"value": reward}}, "metadata": result}
    (log_dir / "details.json").write_text(json.dumps(evaluation, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    (log_dir / "reward.json").write_text(json.dumps({"reward": reward}) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
