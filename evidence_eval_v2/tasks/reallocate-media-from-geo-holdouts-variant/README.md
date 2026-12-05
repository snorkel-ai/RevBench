# Reallocate media budget from geo holdouts (variant)

Plan next quarter's media budget changes from the geo holdout tests.

**One-fact change from the base task:** connected-tv holdout impressions 240,000 -> 30,000 (0.5% of exposed), so the holdout is valid and its incremental ROAS supports an increase.

**Why it matters:** Last-click attribution over-credits retargeting and branded demand; geo holdouts are the standard incrementality test, and holdout contamination is a known failure.

Graded deterministically: action-set F1, zeroed by critical errors (increase_budget, cut_budget, rerun_holdout).
