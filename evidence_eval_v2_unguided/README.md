# Evidence-reasoning v2, unguided condition

The same five portfolio reviews as `evidence_eval_v2`, with identical records (including the misleading analytics summary), but the policy is replaced by a short business brief such as "launch promotions that make the business more money". The brief names no statistical method, no threshold and no check, and holds take no reason code, because a list of reasons would hint at the checks.

Every trap is the only reason for its correct answer: for example exp-trust-badge has a clearly significant lift, so holding it means the model caught the broken split.

**Why:** with the method spelled out, models pass every trap (Muse: 46/46 item decisions in the guided v2). This condition asks whether they apply the same checks when nobody tells them to: stratifying a ramped test, checking the split, using all randomized recipients, comparing pilots with comparison stores, distrusting last-click and contaminated holdouts. The headline measurement is the gap between guided and unguided accuracy on the same items.

**Grading:** per item, against a set of acceptable dispositions. Items whose answer depends on a threshold the brief does not state are not graded (the urgency-subject guardrail in the base case, the annual-plan profit interval, podcast; connected-tv may be rerun or left alone in the base case and increased or rerun in the variant, nonbrand-search may be left alone or increased; self-checkout may be held or sent to a controlled pilot, never scaled). The score is correct items / (graded items + malformed rows). `unwarranted_commits` counts items where the model shipped, launched, scaled or moved budget when that was not acceptable.

## Run

One command runs guided once, unguided three times, and prints the comparison (run with bash):

```sh
bash evidence_eval_v2_unguided/run_compare.sh <tag> 3      # e.g. muse-b2; set LLM_BASE_URL / MODEL for other models
```

The report adds two reliability checks that need no answer key: pass^k (an item passes only if every repeat got it right, with the number of items whose decision changed between repeats) and base/variant consistency (an item whose evidence is identical in both cases must get the same decision).

Or step by step: run the guided set first, then the unguided set with the same model, and compare:

```sh
python3 evidence_eval_v2/run_evidence.py --model <id> --out runs/evidence-v2-<model>-01
python3 evidence_eval_v2_unguided/run_evidence.py --model <id> --out runs/evidence-v2u-<model>-01
python3 evidence_eval_v2_unguided/grade_unguided.py runs/evidence-v2u-<model>-01 \
    --guided runs/evidence-v2-<model>-01 --report reports/compare-<model>.json
```

On Muse: `bash evidence_eval_v2_unguided/run_evidence_muse.sh` (it compares against `runs/evidence-v2-muse-01`).

On Valkyrie, `evidence_eval_v2_unguided/tasks/` is a Harbor dataset (reward = per-item accuracy).
