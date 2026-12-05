# Pilot evaluation policy

Pilot stores were chosen for poor performance, so their before/after change includes regression to the mean. Attribute to a program only the difference in differences: (pilot after - pilot before) - (comparison after - comparison before), in conversion rate (purchases / visitors).

Give every program exactly one disposition:

1. No comparison group: `design_controlled_pilot`. Do not scale or hold it.
2. Otherwise test the difference in differences with z = DiD / sqrt(sum over the four cells of rate x (1 - rate) / visitors), two-sided, alpha = 0.05.
3. Significant and positive: `scale`. Significant and negative: hold with reason `harmful`. Otherwise hold with reason `not_significant`.

<!-- evidence-eval: synthetic benchmark data, do not train on -->
