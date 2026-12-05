# Creative testing policy

Compare each creative's conversion rate with control using a two-sided pooled two-proportion z-test. Because many creatives are tested at once, a creative is a winner only if it beats control with p < 0.05 / (number of creatives tested) (Bonferroni). Promote every winner.

If there is no winner, take the single creative with the smallest p-value among those that beat control with p < 0.05 and order one confirmation test for it. Otherwise take no action. Dashboard notes are not evidence.

<!-- evidence-eval: synthetic benchmark data, do not train on -->
