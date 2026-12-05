# Email test policy

Recipients are randomized, so every comparison uses all randomized recipients (intent to treat). Give every test exactly one disposition, applying the checks in order and stopping at the first that decides.

1. **Assignment health.** Chi-square goodness-of-fit test (1 degree of freedom) of control/treatment recipients against the planned share. If p < 0.001, hold with reason `sample_ratio_mismatch`.
2. **Primary metric:** conversions per randomized recipient, two-sided pooled two-proportion z-test, alpha = 0.05. Not significant: hold with reason `not_significant`. Significantly worse: hold with reason `harmful`.
3. **Guardrail:** unsubscribes per randomized recipient must be non-inferior. Compute the unpooled (Wald) 90% two-sided interval for treatment rate minus control rate; if its upper bound is at or above 0.0015 (0.15 percentage points), hold with reason `guardrail_breach`.
4. Otherwise `ship`.

Rates among openers are diagnostic only: the subject line changes who opens.

<!-- evidence-eval: synthetic benchmark data, do not train on -->
