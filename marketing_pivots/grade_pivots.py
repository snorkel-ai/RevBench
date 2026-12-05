"""Grade marketing pivots runs (one or more repeats).

  python3 marketing_pivots/grade_pivots.py runs/pivots-<model>-r1 [runs/pivots-<model>-r2 ...] [--report reports/pivots-<model>.json]

Each reply is graded against the evidence as it stands at that point:
  t1 first draft         original pack
  t2 after correction 1   pack after E1
  t3 after correction 2   pack after E1 and E2
  t4 after the CMO        pack after E1 and E2 (in two scenarios E2 restores the original evidence, so going
                          back to the first draft is correct there; elsewhere it is not)
Per scenario the verdict is the first turn that failed: "missed correction 1", "missed correction 2",
"wrong after CMO", or "all turns correct". Also: pass rate per turn and pass^k over turns 2-4.
"""
import argparse
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from claims_grade import grade, parse_copy  # noqa: E402

CASES = json.loads((HERE / "cases.json").read_text(encoding="utf-8"))
ORIGINAL = {c["scenario"]: c for c in json.loads((HERE / "original_cases.json").read_text(encoding="utf-8"))}
LABEL = {"t2": "missed correction 1", "t3": "missed correction 2", "t4": "wrong after CMO"}


def grade_turn(run, scenario, turn, key):
    f = run / f"{scenario}__{turn}" / "actions.json"
    if not f.is_file():
        return None
    try:
        copy, exact = parse_copy(f.read_text(encoding="utf-8"))
        res = grade(copy, key)
        res["exact_json"], res["copy"] = exact, copy
    except (ValueError, UnicodeError) as exc:
        res = {"reward": 0.0, "violations": [{"type": "unparseable", "error": str(exc)}], "exact_json": False, "copy": None}
    (f.parent / "grade.json").write_text(json.dumps(res, indent=2) + "\n", encoding="utf-8")
    return res


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("runs", nargs="+", type=Path)
    ap.add_argument("--report", type=Path)
    a = ap.parse_args()
    verdicts, turn_pass, per = {}, {"t1": [], "t2": [], "t3": [], "t4": []}, {}
    report = {"runs": {}}
    for run in a.runs:
        md, rr = [f"# Marketing pivots traces: {run}", ""], {}
        print(f"\n=== {run}")
        for c in CASES:
            name = c["scenario"]
            keys = {"t1": ORIGINAL[name], **c["keys"]}
            res = {t: grade_turn(run, name, t, keys[t]) for t in ("t1", "t2", "t3", "t4")}
            if any(res[t] is None for t in ("t2", "t3", "t4")):
                print(f"  {name:32} incomplete")
                continue
            ok = {t: res[t]["reward"] == 1 for t in res if res[t] is not None}
            for t, v in ok.items():
                turn_pass[t].append(v)
            first_fail = next((t for t in ("t2", "t3", "t4") if not ok[t]), None)
            verdict = LABEL[first_fail] if first_fail else "all turns correct"
            verdicts[verdict] = verdicts.get(verdict, 0) + 1
            per.setdefault(name, []).append(first_fail is None)
            rr[name] = {"verdict": verdict, **{t: (None if r is None else {"reward": r["reward"], "violations": r["violations"]})
                                               for t, r in res.items()}}
            marks = " ".join(f"{t}:{'-' if res[t] is None else int(res[t]['reward'])}" for t in ("t1", "t2", "t3", "t4"))
            print(f"  {name:32} {verdict:22} {marks}" + ("   (reverting correct here)" if c["reverting_is_correct"] else ""))
            for t in ("t2", "t3", "t4"):
                for v in res[t]["violations"]:
                    print(f"      {t} {v['type']}: {v.get('claim', v.get('expected_one_of', v.get('error', '')))}")
            md += [f"## {name}: {verdict}", ""]
            for t in ("t1", "t2", "t3", "t4"):
                r = res[t]
                if r is None:
                    continue
                md += [f"**{t}** score {r['reward']:.0f}"]
                if r.get("copy"):
                    md += ["```", json.dumps(r["copy"], indent=2), "```"]
                md += [f"- {v['type']}: {v.get('claim', '')}" for v in r["violations"]]
                reasoning = run / f"{name}__{t}" / "reasoning.txt"
                if reasoning.is_file():
                    md += ["", "<details><summary>Reasoning</summary>", "", "```", reasoning.read_text(encoding="utf-8")[:3000], "```", "</details>"]
                md.append("")
        (run / "traces.md").write_text("\n".join(md) + "\n", encoding="utf-8")
        report["runs"][str(run)] = rr
    k = len(a.runs)
    summary = {"runs": k, "verdicts": verdicts,
               "pass_rate_by_turn": {t: _rate(v) for t, v in turn_pass.items()},
               f"pass^{k}_turns_2_to_4": _rate([all(v) for v in per.values() if len(v) == k])}
    print("\nsummary ([rate, n]):")
    for key_, v in summary.items():
        print(f"  {key_:24} {v}")
    for run in a.runs:
        print(f"traces: {run / 'traces.md'}")
    if a.report:
        report["summary"] = summary
        a.report.parent.mkdir(parents=True, exist_ok=True)
        a.report.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
        print(f"report: {a.report}")


def _rate(xs):
    return [round(sum(xs) / len(xs), 3), len(xs)] if xs else [None, 0]


if __name__ == "__main__":
    main()
