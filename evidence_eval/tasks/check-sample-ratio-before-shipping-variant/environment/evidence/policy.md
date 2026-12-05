# Experiment readout policy

First check each experiment for sample ratio mismatch: compare the observed control/treatment user counts with the planned split using a chi-square goodness-of-fit test (1 degree of freedom). If p < 0.001, the assignment is broken: file one srm_incident to Analytics and do not evaluate or ship that experiment.

Otherwise compare conversion rates with a two-sided pooled two-proportion z-test at alpha = 0.05. Ship when the treatment is significantly better. Take no action when it is not. Dashboard notes are not evidence.

<!-- evidence-eval: synthetic benchmark data, do not train on -->
