"""Raw logging for model runs. Every HTTP attempt (including failures) is appended to
<run>/trace.jsonl, and each finished case keeps its full request, raw response and reasoning text.
Auth headers and keys are never written."""
import hashlib
import json
import platform
import sys
import time
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

REASONING_FIELDS = ("reasoning_content", "reasoning", "thinking")


def now():
    return datetime.now(timezone.utc).isoformat(timespec="milliseconds")


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


class Client:
    def __init__(self, base, key="", headers=None):
        self.base, self.key, self.headers = base.rstrip("/"), key, headers or {}

    def _request(self, path, body=None, timeout=300):
        headers = {"Content-Type": "application/json",
                   **({"Authorization": "Bearer " + self.key} if self.key else {}), **self.headers}
        req = urllib.request.Request(self.base + path, data=None if body is None else json.dumps(body).encode(),
                                     headers=headers, method="GET" if body is None else "POST")
        with urllib.request.urlopen(req, timeout=timeout) as stream:
            return stream.status, stream.read().decode("utf-8", errors="replace")

    def get(self, path):
        return json.loads(self._request(path)[1])

    def start_run(self, out, model, bundle, extra=None):
        """Record run metadata; appended so resumed runs keep their history."""
        out.mkdir(parents=True, exist_ok=True)
        meta_path = out / "run.json"
        meta = json.loads(meta_path.read_text()) if meta_path.exists() else {"sessions": []}
        meta["sessions"].append({"started_at": now(), "model": model, "endpoint": self.base,
                                 "bundle": str(bundle), "bundle_sha256": sha256_file(bundle),
                                 "argv": sys.argv, "python": platform.python_version(), **(extra or {})})
        meta_path.write_text(json.dumps(meta, indent=2) + "\n", encoding="utf-8")

    def run_case(self, out, group, body, attempts=3):
        """Send one case; log every attempt; save the full trace. Returns reply text or raises."""
        digest = hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest()
        log = out / "trace.jsonl"
        history = []
        for attempt in range(1, attempts + 1):
            entry = {"ts": now(), "case": group, "attempt": attempt, "request_sha256": digest}
            t0 = time.monotonic()
            raw, parsed = None, None
            try:
                status, raw = self._request("/chat/completions", body)
                entry["http_status"] = status
                parsed = json.loads(raw)
                msg = parsed["choices"][0]["message"]
                entry["ok"] = True
            except urllib.error.HTTPError as e:
                raw = e.read().decode("utf-8", errors="replace")
                entry.update(ok=False, http_status=e.code, error=f"HTTPError {e.code}")
            except Exception as e:  # network, timeout, malformed JSON or unexpected shape
                entry.update(ok=False, error=repr(e))
            entry["latency_s"] = round(time.monotonic() - t0, 3)
            entry["response"] = parsed if parsed is not None else raw
            with log.open("a", encoding="utf-8") as f:
                f.write(json.dumps(entry, ensure_ascii=False) + "\n")
            history.append({k: entry[k] for k in ("ts", "attempt", "ok", "latency_s") if k in entry}
                           | ({"error": entry["error"]} if "error" in entry else {}))
            if entry["ok"]:
                break
            time.sleep(3 * attempt)
        else:
            raise RuntimeError(f"{group}: all {attempts} attempts failed; last: {entry.get('error')} "
                               f"{str(entry.get('response'))[:300]}")

        case = out / group
        case.mkdir(parents=True, exist_ok=True)
        text = msg.get("content") or ""
        (case / "request.json").write_text(json.dumps(body, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        (case / "response.json").write_text(json.dumps(parsed, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        reasoning = next((msg[f] for f in REASONING_FIELDS if msg.get(f)), None)
        if reasoning:
            (case / "reasoning.txt").write_text(reasoning if isinstance(reasoning, str)
                                                else json.dumps(reasoning, indent=2), encoding="utf-8")
        choice = parsed["choices"][0]
        (case / "receipt.json").write_text(json.dumps({
            "case": group, "model_requested": body.get("model"), "model_returned": parsed.get("model"),
            "response_id": parsed.get("id"), "endpoint": self.base, "api": "chat/completions",
            "request_sha256": digest, "finish_reason": choice.get("finish_reason"),
            "usage": parsed.get("usage"), "tool_calls_returned": bool(msg.get("tool_calls")),
            "has_reasoning": bool(reasoning), "reply_chars": len(text), "attempts": history,
            "tools_offered": []}, indent=2) + "\n", encoding="utf-8")
        # actions.json last: its presence marks the case complete for resume
        (case / "actions.json").write_text(text, encoding="utf-8")
        return text, entry["latency_s"], choice.get("finish_reason")
