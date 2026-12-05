# Evidence-reasoning v2: portfolio reviews

Version 1 asked for one decision per trap and models passed it. Version 2 is harder in three ways, all of them about evidence rather than volume:

1. **Portfolios.** Each task has 4 or 5 items (experiments, offers, programs, channels), and each item has a different trap. A model has to get every item right to score 1.0.
2. **A wrong-method summary.** Every task includes an `analytics_summary` computed with a plausible but invalid method (pooled across ramp periods, conversion among openers, order lift without cost, before/after without a comparison group, last-click ROAS). The summary is recomputed for each variant, so it stays internally consistent with the data.
3. **Reason codes.** Every item needs a disposition, and holds carry a reason (`sample_ratio_mismatch`, `not_significant`, `harmful`, `guardrail_breach`, `below_breakeven`). A wrong reason shows which check the model skipped or misapplied.

| Task | Items | Traps |
| --- | --- | --- |
| `review-ramped-experiments` | 5 web experiments, some ramped in stages | Simpson's paradox both ways (pooled win that is not real; pooled loss that is a real win), a 22% vs 20% sample ratio mismatch |
| `evaluate-lifecycle-emails` | 5 email tests | Opener-only conversion vs intent to treat, an unsubscribe guardrail whose point estimate passes but whose interval fails, a sample ratio mismatch behind the largest lift |
| `launch-profitable-promotions` | 4 offers | A significant +20% order lift that loses money, a positive profit estimate whose interval includes zero |
| `scale-store-pilots` | 4 store programs | Regression to the mean (+40% before/after, matched by comparison stores), no comparison group, a pilot that improved less than its comparison |
| `reallocate-media-from-geo-holdouts` | 5 channels | 9x last-click ROAS with no incremental return, a contaminated holdout that would otherwise justify an increase, a point estimate above the increase threshold with a lower bound below it |

Each task has a base and a variant that changes one input value, and the expected disposition of exactly one item changes. Reference solutions compute everything from the raw counts with the Python standard library; the statistics were checked against SciPy and statsmodels (Cochran-Mantel-Haenszel) when the tasks were built.

## Run

From the repository root, with any OpenAI-compatible endpoint:

```sh
export LLM_BASE_URL=https://<endpoint>/v1
export LLM_API_KEY=<token>
python3 evidence_eval_v2/run_evidence.py --list-models
python3 evidence_eval_v2/run_evidence.py --model <id> --out runs/evidence-v2-v2-<model>-01
python3 evidence_eval_v2/grade_evidence.py runs/evidence-v2-v2-<model>-01 --report reports/evidence-v2-v2-<model>-01.json
```

On zsh, `bash evidence_eval_v2/run_evidence_muse.sh` prompts for the token and picks the model.

## What the grader reports

- **strict** and **content** scores per case (action-set F1 with critical errors zeroing the case; content strips code fences).
- **item accuracy**: every item decision scored on its own.
- **trap items**: for every trap and every changed fact, whether the model got it right and what it submitted instead.
- **confusions**: counts of `expected -> submitted`, for example `hold:not_significant -> ship`. These are the failure modes.
- **base/variant pairs**: "BASE ONLY" means the model did not act on the one fact that changed.

Every run folder keeps the raw logs: `run.json`, `trace.jsonl` (every HTTP attempt with the raw response), and per case `request.json`, `response.json`, `reasoning.txt` (when returned), `receipt.json`, `actions.json`, plus `grade.json` and `traces.md` from the grader. Keys and auth headers are never written.

## Valkyrie

`evidence_eval_v2/tasks/` is a Harbor dataset in the same format as v1:

```sh
valkyrie dataset push revbench-evidence-v2/v1 evidence_eval_v2/tasks
valkyrie run start --agent oracle --dataset revbench-evidence-v2/v1 --provider modal --follow
```
