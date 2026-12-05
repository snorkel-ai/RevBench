# Media budget policy

Budget decisions use geo holdout tests, never last-click attribution.

1. **Holdout integrity.** If the holdout geos received more than 1% as many ad impressions as the exposed geos, the holdout is contaminated: `rerun_holdout` and make no budget change for that channel.
2. **Incremental return.** Compute the unpooled (Wald) 95% interval for exposed purchase rate minus holdout purchase rate. Convert each bound to incremental ROAS = bound x exposed users x average order value / spend.
3. If the upper bound is below 1.0: `cut_budget`. If the lower bound is above 2.0: `increase_budget`. Otherwise make no change and submit no action for that channel.

<!-- evidence-eval: synthetic benchmark data, do not train on -->
