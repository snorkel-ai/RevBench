"""Run the evidence-reasoning cases through any OpenAI-compatible endpoint (Vercel AI Gateway,
a Modal-hosted model, ...). One fresh request per case, no tools, no history; replies saved verbatim.

From the repo root:
  export LLM_BASE_URL=https://<endpoint>/v1
  export LLM_API_KEY=<token>                      # Modal proxy token: wk-ID.ws-SECRET
  python3 evidence_eval_v2_unguided/run_evidence.py --list-models
  python3 evidence_eval_v2_unguided/run_evidence.py --model <id> --out runs/evidence-v2u-<model>-01
  python3 evidence_eval_v2_unguided/grade_unguided.py runs/evidence-v2u-<model>-01

Saved per run (keys and auth headers are never written):
  run.json              model, endpoint, bundle hash, command line, start time of each session
  trace.jsonl           every HTTP attempt, failures included, with the raw response and latency
  <case>/request.json   exact request body (system + user messages)
  <case>/response.json  raw response (usage, finish_reason, any reasoning fields)
  <case>/reasoning.txt  the model's reasoning text, when the endpoint returns it
  <case>/receipt.json   summary: tokens, latency, finish_reason, attempts
  <case>/actions.json   the reply, verbatim (what gets graded)

Rerunning the same command resumes: cases with actions.json are skipped.
"""
import argparse
import json
import os
import sys
from pathlib import Path
from zipfile import ZipFile

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from llm_trace import Client  # noqa: E402

BUNDLE = HERE / "Evidence-Agent-Inputs.zip"
FILES = ("instruction.md", "app/evidence/policy.md", "app/evidence/records.json")
DELIVERY = ("You are the evaluated agent. The complete contents of your three case files "
            "are in the input. Return the contents you would write to /app/output/actions.json "
            "as a JSON array. Your response will be saved verbatim.")


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--model")
    p.add_argument("--out", type=Path)
    p.add_argument("--list-models", action="store_true")
    p.add_argument("--max-tokens", type=int, help="Optional cap on output tokens")
    p.add_argument("--temperature", type=float, help="Optional; omitted means the endpoint default")
    a = p.parse_args()
    base, key = os.environ.get("LLM_BASE_URL", ""), os.environ.get("LLM_API_KEY", "")
    headers = json.loads(os.environ.get("LLM_HEADERS", "{}") or "{}")
    if not base or not (key or headers):
        p.error("Set LLM_BASE_URL (ending in /v1) and LLM_API_KEY")
    client = Client(base, key, headers)
    if a.list_models:
        for m in client.get("/models").get("data", []):
            print(m.get("id"))
        return
    if not a.model or not a.out:
        p.error("A run needs --model and --out")
    client.start_run(a.out, a.model, BUNDLE, {"max_tokens": a.max_tokens, "temperature": a.temperature})
    with ZipFile(BUNDLE) as z:
        for group in sorted({n.split("/")[0] for n in z.namelist()}):
            if (a.out / group / "actions.json").exists():
                print(f"{group:52} already done")
                continue
            files = {f: z.read(f"{group}/{f}").decode("utf-8") for f in FILES}
            body = {"model": a.model, "messages": [{"role": "system", "content": DELIVERY},
                                                   {"role": "user", "content": json.dumps(files)}]}
            if a.max_tokens:
                body["max_tokens"] = a.max_tokens
            if a.temperature is not None:
                body["temperature"] = a.temperature
            try:
                text, latency, finish = client.run_case(a.out, group, body)
            except RuntimeError as e:
                sys.exit(f"{e}\nSaved cases are kept and every attempt is in {a.out}/trace.jsonl; rerun to resume.")
            print(f"{group:52} saved  {len(text):6} chars  {latency:6.1f}s  finish={finish}")
    print(f"\nGrade with: python3 evidence_eval_v2_unguided/grade_unguided.py {a.out}")


if __name__ == "__main__":
    main()
