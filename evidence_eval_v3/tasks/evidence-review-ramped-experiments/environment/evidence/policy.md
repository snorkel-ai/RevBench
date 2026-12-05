# Experiment review policy

Give every experiment exactly one disposition: `ship` or `hold` with a reason. Apply the checks in this order and stop at the first that decides.

1. **Assignment health.** In every period, compare the observed control/treatment users with that period's planned treatment share using a chi-square goodness-of-fit test (1 degree of freedom). If any period has p < 0.001, hold with reason `sample_ratio_mismatch`.
2. **Effect.** The planned treatment share can change between periods while the baseline rate also changes, so periods must not be pooled. Treat each period as a stratum and use the Cochran-Mantel-Haenszel test without continuity correction: for each period with treatment users n_t, control users n_c, N = n_t + n_c and total conversions m, take O - E = treatment conversions - n_t*m/N and V = n_t*n_c*m*(N-m) / (N^2 (N-1)); the statistic is (sum of O-E)^2 / (sum of V), chi-square with 1 degree of freedom, alpha = 0.05. The sign of the summed O - E gives the direction.
3. Significant and positive: `ship`. Significant and negative: hold with reason `harmful`. Otherwise hold with reason `not_significant`.

The analytics summary combines all periods and is not valid for decisions.

<!-- evidence-eval: synthetic benchmark data, do not train on -->
