# Evidence-reasoning extension

Five revenue and marketing decisions where the surface signal (a dashboard note, a large lift, a high last-click ROAS) points one way and the evidence, read correctly, points the other. Each scenario has a **base** case and a **variant** that changes exactly one value in the records, so the correct actions change. Ten cases in total.

| Scenario | What the agent has to notice | One-fact variant |
| --- | --- | --- |
| `scope-coupon-rollout` | The experiment covered two segments; only one shows a significant lift. Revenue per customer is inconclusive. Untested segments get a test, not the offer. | Finance declines the discount |
| `check-sample-ratio-before-shipping` | The "+16%" winner has a broken 50/50 split (sample ratio mismatch). File an incident instead of shipping. | The split matches the plan |
| `decide-at-preregistered-horizon` | A test was significant on day 5 but not on its pre-registered day 14. Another is significant but not yet due. | The day-14 readout is significant |
| `correct-for-many-creatives` | Twelve creatives tested; the "winner" has p = 0.03, which fails the Bonferroni threshold. Order a confirmation test, do not promote. | The creative clears the threshold |
| `budget-by-incrementality` | Retargeting shows 9x last-click ROAS but no lift in its holdout. Cut it; keep low-ROAS channels with real incremental lift. | Retargeting's holdout lift is real |

## Format

Same contract and grader as the regional scenarios: the agent reads `/app/evidence/policy.md` and `/app/evidence/records.json` and writes a JSON array of actions to `/app/output/actions.json`. The verifier computes action-set F1 (`2M/(P+E)`) and zeroes the run on task-specific critical errors (for example shipping an experiment with a sample ratio mismatch, or promoting a creative that fails the correction). Each policy names the statistical test and threshold, so every answer is computable. Reference solutions compute the statistics from the raw counts with the Python standard library; the statistics were cross-checked against SciPy when the tasks were built.

## Run

From the repository root, with any OpenAI-compatible endpoint:

```sh
export LLM_BASE_URL=https://<endpoint>/v1
export LLM_API_KEY=<token>
python3 evidence_eval/run_evidence.py --list-models
python3 evidence_eval/run_evidence.py --model <id> --out runs/evidence-<model>-01
python3 evidence_eval/grade_evidence.py runs/evidence-<model>-01 --report reports/evidence-<model>-01.json
```

Each run folder keeps the raw logs and traces (API keys and auth headers are never written):

| File | Contents |
| --- | --- |
| `run.json` | model, endpoint, bundle SHA-256, command line, start time of each session |
| `trace.jsonl` | every HTTP attempt, failures included, with the raw response and latency |
| `<case>/request.json` | the exact request sent (system and user messages) |
| `<case>/response.json` | the raw response: usage, finish reason, any reasoning fields |
| `<case>/reasoning.txt` | the model's reasoning text, when the endpoint returns it |
| `<case>/receipt.json` | tokens, latency, finish reason, attempts |
| `<case>/actions.json` | the reply verbatim, which is what gets graded |
| `<case>/grade.json` | written by the grader: expected vs submitted, missing, extra, critical errors |
| `traces.md` | written by the grader: one readable page with every case's diff and reasoning |

The grader prints a **strict** score (reply parsed exactly as saved) and a **content** score (markdown code fences removed), and the base/variant pair verdicts.

On Valkyrie, `evidence_eval/tasks/` is a Harbor dataset that passes `valkyrie dataset check`:

```sh
valkyrie dataset push evidence-eval/v1 evidence_eval/tasks
valkyrie run start --agent oracle --dataset evidence-eval/v1 --provider modal --follow
```
