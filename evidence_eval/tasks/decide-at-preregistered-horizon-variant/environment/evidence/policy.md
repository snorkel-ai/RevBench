# Fixed-horizon policy

Each experiment has a pre-registered length (planned_days). Interim cumulative results are for monitoring only and never justify a decision. While today < planned_days, take no action.

On or after the planned day, use only the cumulative row for the planned day. Compare conversion rates with a two-sided pooled two-proportion z-test at alpha = 0.05. Ship when the treatment is significantly better; otherwise stop the test without shipping.

<!-- evidence-eval: synthetic benchmark data, do not train on -->
