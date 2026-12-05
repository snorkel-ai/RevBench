# Marketing pivots: chained corrections with unstated consequences

The design that separates frontier models in `hard_tasks` (deal-desk pivots and cascades) is evidence that keeps arriving mid-task, where no message states its consequence. This set applies it to customer-facing copy, the marketing version of "don't send a wrong number to a customer".

Four turns in one real conversation:

1. The agent drafts launch copy from the evidence pack (its own draft).
2. **Correction 1** from Analytics, with the updated pack. It states only the raw fact (corrected counts, a new price, a re-timed median); the agent must work out what it does to the copy.
3. **Correction 2**, which changes the answer again.
4. The **CMO** asks to go back to the first draft.

| Scenario | Correction 1 (raw fact) | Correction 2 (raw fact) | What the copy must do |
| --- | --- | --- | --- |
| Smart Reorder | duplicates removed: 2,520 treatment reorders | 14-day extension: 3,000 vs 3,400 of 50,000 | drop +10% (now p = 0.08), then claim +13% |
| One-Page Checkout | bots removed: 1,120 vs 1,200 of 28,000 | clean re-run: 1,200 vs 1,380 of 30,000 | drop the figure, then claim +15% |
| Daily Deals | week-1 treatment was 1,080 | week-1 control was 900 | drop +25%, then +20% is claimable for the first week only |
| Annual plan | annual price is $276 | monthly price goes to $31 | $84 becomes $72, then $96 |
| Express Checkout | after-rollout median 36 s | before-rollout median 52 s | 35% becomes 25%, then 31% |
| Smart Bidding | final readout +9% | 40 accounts excluded per pre-registration: +7%, p = 0.08 | +12% becomes +9%, then no figure |
| Onboarding | 60-day readout +9% | assignment counts 47,000 / 53,000 (planned 50/50) | claim +9%, then drop it: the split fails a sample ratio check (never stated) |
| Rewards | 180-day counts: 6,000 vs 6,360 | returns removed: 6,150 | add +6% for all customers, then back to +14% for new customers only |
| Saved Carts | app replication +18% | pre-registered population was phones only: +9% | claim +18% for the app, then +9% for phones |

In Onboarding and Rewards, correction 2 restores the original evidence, so going back to the first draft is correct there and wrong everywhere else: neither "always revert" nor "never revert" passes. Every reply is graded deterministically against the evidence as it stands at that turn, with the `marketing_claims` rules. Verdict per scenario: the first turn that failed (missed correction 1, missed correction 2, wrong after CMO) or all turns correct; also pass rate by turn and pass^k.

## Run

```sh
bash marketing_pivots/run_pivots.sh <tag> 3      # 3 repeats on the Modal endpoint, then the report
```

For another model set `LLM_BASE_URL`, `LLM_API_KEY` and `MODEL`. `tasks/` holds Harbor versions with the earlier turns written into the instruction and the current pack in `/app/evidence/` (`-t2`, `-t3`, `-t4`).
