"""Run Harbor task folders through an OpenAI-compatible chat endpoint (no tools), then grade each with
the task's own tests/grade.py. For tasks whose evidence fits in one request, such as hard_tasks/.

  export LLM_BASE_URL=https://<endpoint>/v1 ; export LLM_API_KEY=<token>
  python3 tools/run_harbor_chat.py <tasks_dir> --model <id> --out runs/<name> [--only deal-desk-queue-1 ...]

The model receives instruction.md and every file under environment/evidence/ (as /app/evidence/<name>)
and returns the contents of /app/output/actions.json. Replies are saved verbatim with raw logs (see
llm_trace.py). Grading calls `python3 tests/grade.py <actions.json> <log_dir>`; graders that only read
fixed container paths are run with those paths rewritten to the run folder.
"""
import argparse
import json
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "evidence_eval_v3"))
from llm_trace import Client  # noqa: E402

DELIVERY = ("You are the evaluated agent. The task instruction and the complete contents of every file under "
            "/app/evidence/ are in the input. Return the contents you would write to /app/output/actions.json "
            "as a JSON array, with no other text. Your response will be saved verbatim.")
FENCE = re.compile(r"```[a-zA-Z]*\s*\n(.*?)\n?\s*```", re.S)


def grade(task, case_dir):
    actions = case_dir / "actions.json"
    log_dir = case_dir / "verifier"
    log_dir.mkdir(exist_ok=True)
    src = (task / "tests" / "grade.py").read_text(encoding="utf-8")
    if "sys.argv" in src:
        cmd = [sys.executable, str(task / "tests" / "grade.py"), str(actions), str(log_dir)]
        subprocess.run(cmd, cwd=task / "tests", capture_output=True, timeout=120)
    else:
        patched = (src.replace('"/app/output/actions.json"', json.dumps(str(actions)))
                   .replace('"/logs/verifier"', json.dumps(str(log_dir)))
                   .replace('Path("/app/output")', f'Path({json.dumps(str(case_dir))})'))
        with tempfile.NamedTemporaryFile("w", suffix=".py", dir=task / "tests", delete=False) as f:
            f.write(patched)
        try:
            subprocess.run([sys.executable, f.name], cwd=task / "tests", capture_output=True, timeout=120)
        finally:
            os.unlink(f.name)
    try:
        return json.loads((log_dir / "reward.json").read_text())["reward"], json.loads((log_dir / "details.json").read_text())
    except (OSError, ValueError):
        return 0.0, {"error": "grader produced no result"}


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("tasks_dir", type=Path)
    p.add_argument("--model", required=True)
    p.add_argument("--out", type=Path, required=True)
    p.add_argument("--only", nargs="*")
    p.add_argument("--grade-only", action="store_true")
    a = p.parse_args()
    a.tasks_dir, a.out = a.tasks_dir.resolve(), a.out.resolve()
    tasks = sorted(d for d in a.tasks_dir.iterdir() if (d / "instruction.md").is_file() and (d / "tests").is_dir())
    if a.only:
        tasks = [t for t in tasks if t.name in a.only]
    client = None
    if not a.grade_only:
        base, key = os.environ.get("LLM_BASE_URL", ""), os.environ.get("LLM_API_KEY", "")
        if not base or not key:
            p.error("Set LLM_BASE_URL and LLM_API_KEY")
        client = Client(base, key)
        client.start_run(a.out, a.model, a.tasks_dir / tasks[0].name / "instruction.md")
    rows = []
    for t in tasks:
        case = a.out / t.name
        if client and not (case / "actions.json").exists():
            files = {"instruction.md": (t / "instruction.md").read_text(encoding="utf-8")}
            for f in sorted((t / "environment" / "evidence").rglob("*")):
                if f.is_file():
                    files["/app/evidence/" + str(f.relative_to(t / "environment" / "evidence"))] = f.read_text(encoding="utf-8")
            body = {"model": a.model, "messages": [{"role": "system", "content": DELIVERY},
                                                   {"role": "user", "content": json.dumps(files)}]}
            try:
                text, lat, fin = client.run_case(a.out, t.name, body)
                print(f"{t.name:44} saved {len(text):6} chars {lat:6.1f}s finish={fin}")
            except RuntimeError as e:
                print(f"{t.name:44} FAILED: {str(e)[:200]}")
                continue
        if not (case / "actions.json").exists():
            continue
        strict, details = grade(t, case)
        # content score: same grader on the JSON array extracted from any prose or fences
        text = (case / "actions.json").read_text(encoding="utf-8")
        blocks = FENCE.findall(text)
        extracted = blocks[-1] if blocks else text[text.find("["): text.rfind("]") + 1] if "[" in text else text
        content = strict
        if extracted.strip() != text.strip():
            alt = case / "content"
            alt.mkdir(exist_ok=True)
            (alt / "actions.json").write_text(extracted, encoding="utf-8")
            content, _ = grade(t, alt)
        rows.append({"task": t.name, "strict": strict, "content": content, "details": details.get("metadata", details)})
        print(f"  {t.name:42} strict {strict:.3f}  content {content:.3f}")
    if rows:
        print(f"\nmean strict {sum(r['strict'] for r in rows)/len(rows):.3f}  mean content {sum(r['content'] for r in rows)/len(rows):.3f}  ({len(rows)} tasks)")
        (a.out / "scores.json").write_text(json.dumps(rows, indent=2) + "\n", encoding="utf-8")
        print(f"scores: {a.out / 'scores.json'}")


if __name__ == "__main__":
    main()
