# Set budgets by incremental return, not last-click (variant)

Each paid channel ran a one-week holdout. Decide which channel budgets to cut.

**One-fact change from the base task:** retargeting exposed purchases 1520 -> 1720, so its holdout lift is significant and its incremental ROAS clears 1.0.

**Why it matters:** Last-click attribution credits retargeting for purchases that would have happened anyway; holdout tests measure incremental impact.

Graded deterministically: action-set F1, zeroed by critical errors (cut_budget).
