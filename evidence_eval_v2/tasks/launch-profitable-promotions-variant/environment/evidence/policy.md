# Promotion launch policy

Give every offer exactly one disposition, applying the checks in order.

1. **Assignment health.** Chi-square goodness-of-fit test (1 degree of freedom) of control/treatment visitors against the planned share; p < 0.001 means hold with reason `sample_ratio_mismatch`.
2. **Orders.** Two-sided pooled two-proportion z-test of orders per visitor, alpha = 0.05. Unless treatment is significantly higher, hold with reason `not_significant`.
3. **Profit.** Profit per visitor is order rate x margin per order in control, and order rate x (margin per order - offer cost per order) in treatment. Compute the 95% interval for treatment minus control profit per visitor with variance (margin - cost)^2 * p_t(1-p_t)/n_t + margin^2 * p_c(1-p_c)/n_c and z = 1.96. If the lower bound is at or below zero, hold with reason `below_breakeven`.
4. Otherwise `launch`.

<!-- evidence-eval: synthetic benchmark data, do not train on -->
