"""Grade saved submissions on the evaluator host after inference finishes."""
import argparse
import json
import runpy
import sys
from pathlib import Path

from run_blind_revenue import cases, verified_bundle

HERE = Path(__file__).resolve().parent
TASKS = HERE.parent / "tasks"


def score_case(case_id, submissions, variant_actions):
    kind, name = case_id.split("-", 1)
    tests = TASKS / name / "tests"
    key = json.loads((tests / "expected.json").read_text(encoding="utf-8"))
    if kind == "variant":
        key["actions"] = variant_actions[name]
    verifier = runpy.run_path(str(tests / "grade.py"))
    submission = submissions / case_id / "actions.json"
    if not submission.is_file():
        return {"status": "missing", "reward": None}
    try:
        rows = json.loads(submission.read_text(encoding="utf-8"),
                          object_pairs_hook=verifier["unique_keys"])
        return {"status": "graded", **verifier["grade"](rows, key)}
    except (ValueError, UnicodeError, RecursionError) as exc:
        return {"status": "invalid", "reward": 0.0, "error": str(exc)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("submissions", type=Path, help="Run directory containing <case-id>/actions.json")
    parser.add_argument("--report", type=Path, help="Write evaluator-only JSON diagnostics to this path")
    args = parser.parse_args()
    if not args.submissions.is_dir():
        parser.error("The submissions directory does not exist")
    with verified_bundle(HERE / "RevBench-Agent-Inputs.zip") as archive:
        groups = cases(archive)
    variants = json.loads((HERE / "variant_actions.json").read_text(encoding="utf-8"))
    results = {group: score_case(group, args.submissions, variants) for group in groups}
    rewards = [result["reward"] for result in results.values() if result["reward"] is not None]
    complete = len(rewards) == len(groups)
    mean = sum(rewards) / len(groups) if complete else None
    report = {"complete": complete, "submitted": len(rewards), "expected": len(groups),
              "mean_reward": mean, "cases": results}
    for group, result in results.items():
        score = "missing" if result["reward"] is None else f"{result['reward']:.4f}"
        print(f"{group:48} {score}")
    print(f"Submitted {len(rewards)}/{len(groups)}")
    print(f"Mean reward: {mean:.4f}" if complete else "Incomplete run; aggregate score withheld.")
    if args.report:
        args.report.parent.mkdir(parents=True, exist_ok=True)
        args.report.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    return 0 if complete else 1


if __name__ == "__main__":
    sys.exit(main())
