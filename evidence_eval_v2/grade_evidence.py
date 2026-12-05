"""Grade one or more runs of the evidence-reasoning cases.

  python3 evidence_eval_v2/grade_evidence.py runs/evidence-v2-opus-01 [runs/evidence-v2-opus-02 ...] [--report out.json]

For each case it reports two scores with the task's own deterministic grader:
  strict   - the reply parsed exactly as saved (what the official verifier does)
  content  - the same reply with surrounding markdown code fences removed, to separate
             formatting failures from reasoning failures
and the base/variant pair analysis: a model that gets the base right but the variant wrong
did not act on the one fact that changed.

It also scores every item decision separately and lists, for each trap item, whether the model
fell for it, plus a count of (expected -> submitted) confusions: these are the failure modes.

It also writes, inside each run folder:
  <case>/grade.json  expected actions, submitted actions, matched / missing / extra / critical
  traces.md          one readable page per run: each case's score, diff against the key,
                     tokens and latency, and the model's reasoning when it was returned
"""
import argparse
import json
import re
import runpy
from pathlib import Path

HERE = Path(__file__).resolve().parent
TASKS = HERE / "tasks"
PAIRS = json.loads((HERE / "pairs.json").read_text(encoding="utf-8"))
FENCE = re.compile(r"^\s*```[a-zA-Z]*\s*\n?(.*?)\n?\s*```\s*$", re.S)
REASONING_PREVIEW = 4000


def task_dir(case_id):
    kind, name = case_id.split("-", 1)
    return TASKS / (name if kind == "base" else f"{name}-variant")


def score(case_id, text, strip):
    tests = task_dir(case_id) / "tests"
    verifier = runpy.run_path(str(tests / "grade.py"))
    key = json.loads((tests / "expected.json").read_text(encoding="utf-8"))
    if strip:
        m = FENCE.match(text)
        text = m.group(1) if m else text
    try:
        rows = json.loads(text, object_pairs_hook=verifier["unique_keys"])
        r = verifier["grade"](rows, key)
        return r["reward"], {**r, "submitted": rows}
    except (ValueError, UnicodeError, RecursionError, KeyError, TypeError) as exc:
        return 0.0, {"error": f"{type(exc).__name__}: {exc}"}


def read_json(path):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None


def grade_run(run):
    out = {}
    for pair in PAIRS:
        for case_id in (pair["base"], pair["variant"]):
            f = run / case_id / "actions.json"
            if not f.is_file():
                out[case_id] = {"status": "missing"}
                continue
            text = f.read_text(encoding="utf-8")
            s, sd = score(case_id, text, strip=False)
            c, cd = score(case_id, text, strip=True)
            expected = json.loads((task_dir(case_id) / "tests" / "expected.json").read_text(encoding="utf-8"))
            res = {"status": "graded", "case": case_id, "scenario": pair["scenario"],
                   "strict": s, "content": c, "format_only_failure": s < c,
                   "strict_error": sd.get("error"), "content_details": cd,
                   "expected_actions": expected["actions"],
                   "receipt": read_json(run / case_id / "receipt.json")}
            (run / case_id / "grade.json").write_text(json.dumps(res, indent=2) + "\n", encoding="utf-8")
            out[case_id] = res
    return out


def label(rows):
    if not rows:
        return "no action"
    return " + ".join(sorted(r.get("type", "?") + (":" + r["reason"] if "reason" in r else "") for r in rows))


def items_view(res, pair, case_id):
    """Per-item comparison: what the key expects for each item vs what was submitted."""
    r = res.get(case_id, {})
    if r.get("status") != "graded":
        return {}
    sub = r["content_details"].get("submitted") if "error" not in r["content_details"] else None
    view = {}
    targets = list(pair.get("items", [])) + [x.get("target") for x in (sub or []) if isinstance(x, dict)]
    for tgt in dict.fromkeys(targets):
        exp = [a for a in r["expected_actions"] if a["target"] == tgt]
        got = None if sub is None else [a for a in sub if isinstance(a, dict) and a.get("target") == tgt]
        ok = got is not None and sorted(map(json.dumps, exp)) == sorted(map(json.dumps, got))
        view[tgt] = {"expected": label(exp), "submitted": "unparseable" if got is None else label(got), "correct": ok}
    return view


def failure_modes(res):
    """Item-level accuracy, trap outcomes and (expected -> submitted) confusion counts."""
    modes, traps, total, right = {}, [], 0, 0
    for pair in PAIRS:
        for case_id, kind in ((pair["base"], "base"), (pair["variant"], "variant")):
            view = items_view(res, pair, case_id)
            for tgt, v in view.items():
                total += 1
                right += v["correct"]
                if not v["correct"]:
                    key = f"{v['expected']}  ->  {v['submitted']}"
                    modes[key] = modes.get(key, 0) + 1
                note = pair.get("traps", {}).get(tgt) if kind == "base" else (
                    "changed fact: " + pair["change"] if tgt in pair.get("changed_targets", []) else None)
                if note:
                    traps.append({"case": case_id, "item": tgt, "trap": note, **v})
    return {"item_accuracy": right / total if total else None, "items_graded": total,
            "confusions": dict(sorted(modes.items(), key=lambda kv: -kv[1])), "traps": traps}


def pair_verdicts(res):
    verdicts = {}
    for pair in PAIRS:
        b, v = res.get(pair["base"], {}), res.get(pair["variant"], {})
        if b.get("status") != "graded" or v.get("status") != "graded":
            continue
        bok, vok = b["content"] == 1.0, v["content"] == 1.0
        verdicts[pair["scenario"]] = {(True, True): "both right", (True, False): "BASE ONLY - missed the changed fact",
                                      (False, True): "variant only", (False, False): "neither"}[(bok, vok)]
    return verdicts


def fmt_rows(rows):
    return "\n".join("    " + json.dumps(r, sort_keys=True) for r in rows) or "    (none)"


def write_traces(run, res, verdicts):
    change = {p["scenario"]: p["change"] for p in PAIRS}
    lines = [f"# Traces: {run}", ""]
    meta = read_json(run / "run.json")
    if meta:
        s = meta["sessions"][-1]
        lines += [f"Model `{s.get('model')}` at `{s.get('endpoint')}`, started {s.get('started_at')}, "
                  f"bundle sha256 `{s.get('bundle_sha256', '')[:12]}`", ""]
    lines += ["| case | strict | content | finish | tokens in/out | latency |", "|---|---|---|---|---|---|"]
    for case_id, r in res.items():
        if r["status"] != "graded":
            lines.append(f"| {case_id} | missing | | | | |")
            continue
        rc = r.get("receipt") or {}
        u = rc.get("usage") or {}
        lat = sum(a.get("latency_s", 0) for a in rc.get("attempts", [])[-1:])
        lines.append(f"| {case_id} | {r['strict']:.2f} | {r['content']:.2f} | {rc.get('finish_reason', '')} | "
                     f"{u.get('prompt_tokens', '')}/{u.get('completion_tokens', '')} | {lat:.1f}s |")
    lines += ["", "## Pairs", ""] + [f"- **{k}**: {v}  (variant: {change[k]})" for k, v in verdicts.items()]
    fm = failure_modes(res)
    if fm["traps"]:
        lines += ["", "## Trap items", "", "| case | item | trap | expected | submitted | ok |", "|---|---|---|---|---|---|"]
        lines += [f"| {x['case']} | {x['item']} | {x['trap']} | {x['expected']} | {x['submitted']} | "
                  f"{'yes' if x['correct'] else '**no**'} |" for x in fm["traps"]]
    if fm["confusions"]:
        lines += ["", "## Confusions (expected -> submitted)", ""] + [f"- {v} x `{k}`" for k, v in fm["confusions"].items()]
    for case_id, r in res.items():
        if r["status"] != "graded":
            continue
        d = r["content_details"]
        lines += ["", f"## {case_id}: strict {r['strict']:.2f}, content {r['content']:.2f}"
                  + ("  (formatting only)" if r["format_only_failure"] else ""), ""]
        if r["strict_error"]:
            lines.append(f"Strict parse error: `{r['strict_error']}`")
        if "error" in d:
            lines += [f"Content parse error: `{d['error']}`", "", "Raw reply:", "```",
                      (run / case_id / "actions.json").read_text(encoding="utf-8")[:3000], "```"]
        else:
            lines += ["```", "expected:", fmt_rows(r["expected_actions"]), "submitted:", fmt_rows(d["submitted"]),
                      "missing:", fmt_rows(d["missing"]), "extra:", fmt_rows(d["extra"]),
                      "critical:", fmt_rows(d["critical_extra"] + d["critical_missing"]), "```"]
        reasoning = run / case_id / "reasoning.txt"
        if reasoning.is_file():
            text = reasoning.read_text(encoding="utf-8")
            lines += ["", f"<details><summary>Reasoning ({len(text)} chars, full text in "
                      f"{case_id}/reasoning.txt)</summary>", "", "```", text[:REASONING_PREVIEW], "```", "</details>"]
    (run / "traces.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("runs", nargs="+", type=Path)
    ap.add_argument("--report", type=Path)
    a = ap.parse_args()
    report = {}
    for run in a.runs:
        res = grade_run(run)
        verdicts = pair_verdicts(res)
        write_traces(run, res, verdicts)
        fm = failure_modes(res)
        report[str(run)] = {"cases": res, "pairs": verdicts, "failure_modes": fm}
        print(f"\n=== {run}")
        print(f"{'case':52} {'strict':>7} {'content':>8}")
        for case_id, r in res.items():
            if r["status"] == "missing":
                print(f"{case_id:52} {'missing':>7}")
                continue
            flag = "  <- formatting only" if r["format_only_failure"] else ""
            print(f"{case_id:52} {r['strict']:7.2f} {r['content']:8.2f}{flag}")
        graded = [r for r in res.values() if r["status"] == "graded"]
        if graded and len(graded) == len(res):
            print(f"mean strict {sum(r['strict'] for r in graded)/len(graded):.3f}   "
                  f"mean content {sum(r['content'] for r in graded)/len(graded):.3f}")
        else:
            print(f"incomplete run: {len(graded)}/{len(res)} cases")
        print("pairs (content score, 1.0 = correct):")
        for k, v in verdicts.items():
            print(f"  {k:44} {v}")
        if fm["items_graded"]:
            print(f"item accuracy {fm['item_accuracy']:.3f} over {fm['items_graded']} item decisions")
            print("trap items (x = fell for it):")
            for tr in fm["traps"]:
                print(f"  {'ok' if tr['correct'] else 'x '} {tr['case']:44} {tr['item']:22} {tr['trap'][:70]}")
                if not tr["correct"]:
                    print(f"       expected {tr['expected']}, submitted {tr['submitted']}")
            if fm["confusions"]:
                print("confusions (expected -> submitted):")
                for k, v in fm["confusions"].items():
                    print(f"  {v:3}  {k}")
        print(f"traces: {run / 'traces.md'}")
    if a.report:
        a.report.parent.mkdir(parents=True, exist_ok=True)
        a.report.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
        print(f"\nreport: {a.report}")


if __name__ == "__main__":
    main()
