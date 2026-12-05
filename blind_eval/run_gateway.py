"""Run the blind regional eval through ANY OpenAI-compatible endpoint (Vercel AI Gateway, a
Modal-hosted model, a local vLLM server...). Output layout matches run_blind_revenue.py, so
blind_eval/grade_run.py grades it unchanged.

Put this file in blind_eval/ next to RevBench-Agent-Inputs.zip, then from the repo root:

  export LLM_BASE_URL=https://<endpoint>/v1      # must serve /chat/completions
  export LLM_API_KEY=<token>                   # sent as "Authorization: Bearer <token>"
  # Modal proxy tokens (wk-/ws-) go in headers instead:
  #   export LLM_HEADERS='{"Modal-Key": "wk-...", "Modal-Secret": "ws-..."}'
  python3 blind_eval/run_gateway.py blind_eval/RevBench-Agent-Inputs.zip --list-models
  python3 blind_eval/run_gateway.py blind_eval/RevBench-Agent-Inputs.zip --model <id> --out runs/<name>
  python3 blind_eval/grade_run.py runs/<name> --report reports/<name>.json

Each case is one fresh request with the same three files and the same instruction text as the
official runner, no tools and no history. The reply is saved verbatim (no fence stripping), so
formatting mistakes are graded exactly as in the official mode. Cases already present in --out are
skipped, so you can rerun the same command to resume after an error.

Raw logs (keys and auth headers are never written): run.json (model, endpoint, bundle hash, command),
trace.jsonl (every HTTP attempt, failures included, with raw response and latency), and per case
request.json, response.json, reasoning.txt (when returned) and receipt.json (tokens, finish_reason).
"""
import argparse
import json
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from run_blind_revenue import DELIVERY, FILES, cases, verified_bundle  # noqa: E402
from llm_trace import Client  # noqa: E402

BASE = os.environ.get("LLM_BASE_URL", "").rstrip("/")
KEY = os.environ.get("LLM_API_KEY", "")
EXTRA_HEADERS = json.loads(os.environ.get("LLM_HEADERS", "{}") or "{}")


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("archive", type=Path)
    p.add_argument("--model")
    p.add_argument("--out", type=Path)
    p.add_argument("--list-models", action="store_true")
    p.add_argument("--max-tokens", type=int, default=None, help="Optional cap on output tokens")
    a = p.parse_args()
    if not BASE or not (KEY or EXTRA_HEADERS):
        p.error("Set LLM_BASE_URL (ending in /v1) and LLM_API_KEY or LLM_HEADERS")
    client = Client(BASE, KEY, EXTRA_HEADERS)
    if a.list_models:
        for m in client.get("/models").get("data", []):
            print(m.get("id"))
        return
    if not a.model or not a.out:
        p.error("A run needs --model and --out")
    client.start_run(a.out, a.model, a.archive, {"max_tokens": a.max_tokens})
    with verified_bundle(a.archive) as archive:
        for group in cases(archive):
            case = a.out / group
            if (case / "actions.json").exists():
                print(f"{group:48} already done, skipping")
                continue
            files = {f: archive.read(f"{group}/{f}").decode("utf-8") for f in FILES}
            body = {"model": a.model,
                    "messages": [{"role": "system", "content": DELIVERY},
                                 {"role": "user", "content": json.dumps(files)}]}
            if a.max_tokens:
                body["max_tokens"] = a.max_tokens
            try:
                text, latency, finish = client.run_case(a.out, group, body)
            except RuntimeError as e:
                sys.exit(f"{e}\nCompleted cases are saved and every attempt is in {a.out}/trace.jsonl; rerun to resume.")
            print(f"{group:48} saved ({len(text)} chars, {latency:.1f}s, finish={finish})")
    print(f"\nDone. Grade with: python3 blind_eval/grade_run.py {a.out} --report reports/{a.out.name}.json")


if __name__ == "__main__":
    main()
