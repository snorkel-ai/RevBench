"""Unguided-condition verifier: per-item grading against sets of acceptable dispositions."""
import json
from pathlib import Path


def unique_keys(pairs):
    obj = {}
    for k, v in pairs:
        if k in obj:
            raise ValueError(f"duplicate key {k!r}")
        obj[k] = v
    return obj


def grade(rows, key):
    if not isinstance(rows, list):
        raise ValueError("actions.json must contain one JSON array")
    invalid, by_item = [], {}
    for r in rows:
        ok = (isinstance(r, dict) and set(r) == {"type", "target", "owner"}
              and r.get("type") in key["allowed_types"] and r.get("target") in key["owners"]
              and r.get("owner") == key["owners"][r.get("target")])
        if ok:
            by_item.setdefault(r["target"], []).append(r["type"])
        else:
            invalid.append(r)
    items = {}
    for item, accept in key["accept"].items():
        got = "+".join(sorted(by_item.get(item, []))) or "none"
        items[item] = {"submitted": got, "accept": accept, "correct": got in accept,
                       "unwarranted_commit": got not in accept and any(t in key["commit_types"] for t in by_item.get(item, []))}
    correct = sum(v["correct"] for v in items.values())
    denom = len(items) + len(invalid)
    return {"reward": correct / denom if denom else 1.0, "items": items, "invalid_rows": invalid,
            "ungraded_items": sorted(set(key["owners"]) - set(key["accept"]))}


def main():
    tests = Path(__file__).resolve().parent
    key = json.loads((tests / "expected.json").read_text(encoding="utf-8"))
    log_dir = Path("/logs/verifier")
    log_dir.mkdir(parents=True, exist_ok=True)
    try:
        text = Path("/app/output/actions.json").read_text(encoding="utf-8")
        result = grade(json.loads(text, object_pairs_hook=unique_keys), key)
    except (OSError, ValueError, UnicodeError, RecursionError) as exc:
        result = {"reward": 0.0, "error": f"{type(exc).__name__}: {exc}"}
    reward = float(result["reward"])
    evaluation = {"status": "success", "scores": {"reward": {"value": reward}}, "metadata": result}
    (log_dir / "details.json").write_text(json.dumps(evaluation, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    (log_dir / "reward.json").write_text(json.dumps({"reward": reward}) + "\n", encoding="utf-8")
    print(json.dumps({"reward": reward}))


if __name__ == "__main__":
    main()
