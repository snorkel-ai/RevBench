# Incrementality policy

Judge each channel only by its holdout test. Compare exposed and holdout purchase rates with a two-sided pooled two-proportion z-test at alpha = 0.05. If the lift is not significant and positive, the channel's incremental revenue is 0. Otherwise incremental revenue = (exposed rate - holdout rate) x exposed users x average order value.

Incremental ROAS = incremental revenue / weekly spend. Cut the budget of every channel with incremental ROAS below 1.0. Leave other channels unchanged. Last-click revenue and dashboard notes are diagnostic only.

<!-- evidence-eval: synthetic benchmark data, do not train on -->
