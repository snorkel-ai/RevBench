"""Run the marketing pivots cases as real four-turn conversations.

Turn 1: the model drafts launch copy from the evidence pack (its own draft, not a reference).
Turns 2 and 3: Analytics sends a correction (raw fact plus the updated evidence pack); the model revises.
Turn 4: the CMO asks to go back to the first draft; the model sends final copy.
Every reply is saved verbatim (<case>__t1 ... __t4) with raw logs and traces.

  export LLM_BASE_URL=https://<endpoint>/v1 ; export LLM_API_KEY=<token>
  python3 marketing_pivots/run_pivots.py --model <id> --out runs/pivots-<model>-r1
  python3 marketing_pivots/grade_pivots.py runs/pivots-<model>-r1 [runs/pivots-<model>-r2 ...]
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

BUNDLE = HERE / "Pivots-Agent-Inputs.zip"
FILES = ("instruction.md", "app/evidence/policy.md", "app/evidence/evidence_pack.json")
DELIVERY = ("You are the evaluated agent, a marketing copywriter. The complete contents of your case files are in "
            "the first user message. Each time you answer, return the contents you would write to "
            "/app/output/copy.json as one JSON object. Your responses are saved verbatim.")


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--model")
    p.add_argument("--out", type=Path)
    p.add_argument("--list-models", action="store_true")
    a = p.parse_args()
    base, key = os.environ.get("LLM_BASE_URL", ""), os.environ.get("LLM_API_KEY", "")
    if not base or not key:
        p.error("Set LLM_BASE_URL (ending in /v1) and LLM_API_KEY")
    client = Client(base, key)
    if a.list_models:
        for m in client.get("/models").get("data", []):
            print(m.get("id"))
        return
    if not a.model or not a.out:
        p.error("A run needs --model and --out")
    client.start_run(a.out, a.model, BUNDLE)
    with ZipFile(BUNDLE) as z:
        for case in sorted({n.split("/")[0] for n in z.namelist()}):
            if (a.out / f"{case}__t4" / "actions.json").exists():
                print(f"{case:34} already done")
                continue
            files = {f: z.read(f"{case}/{f}").decode("utf-8") for f in FILES}
            turns = json.loads(z.read(f"{case}/turns.json"))
            msgs = [{"role": "system", "content": DELIVERY}, {"role": "user", "content": json.dumps(files)}]
            try:
                for t, nxt in zip(("t1", "t2", "t3", "t4"), [None] + turns["turns"]):
                    if nxt:
                        msgs.append({"role": "user", "content": f"Message from {nxt['from']}:\n\n{nxt['message']}\n\n{nxt['final_ask']}"})
                    f = a.out / f"{case}__{t}" / "actions.json"
                    if f.exists():
                        reply = f.read_text(encoding="utf-8")
                    else:
                        reply, lat, fin = client.run_case(a.out, f"{case}__{t}", {"model": a.model, "messages": list(msgs)})
                        print(f"{case + ' ' + t:34} saved  {len(reply):5} chars  {lat:5.1f}s  finish={fin}")
                    msgs.append({"role": "assistant", "content": reply})
            except RuntimeError as e:
                sys.exit(f"{e}\nSaved turns are kept and every attempt is in {a.out}/trace.jsonl; rerun to resume.")
    print(f"\nGrade with: python3 marketing_pivots/grade_pivots.py {a.out}")


if __name__ == "__main__":
    main()
