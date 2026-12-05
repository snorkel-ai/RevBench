# Reallocate media budget from geo holdouts

Plan next quarter's media budget changes from the geo holdout tests.

Read `/app/evidence/policy.md` and `/app/evidence/records.json`. The records are the operating snapshot at the decision point. Prior activity in the records has already happened.

Submit the operations to queue at this checkpoint as one JSON array in `/app/output/actions.json`. Every object needs a string `type`, string `target`, and exactly the additional fields defined for that operation. Use row IDs as supplied, whole numbers for numeric fields and strings for IDs. Array order is immaterial. Submit an empty array if no action is due.

- `cut_budget` - target=channel ID, owner=channel owner
- `increase_budget` - target=channel ID, owner=channel owner
- `rerun_holdout` - target=channel ID, owner=channel owner

## Earlier in this thread

You reviewed the earlier export and submitted these actions (also in `/app/evidence/prior_actions.json`):

```json
[
  {
    "type": "cut_budget",
    "target": "retargeting",
    "owner": "perf-media"
  },
  {
    "type": "rerun_holdout",
    "target": "connected-tv",
    "owner": "brand-media"
  },
  {
    "type": "increase_budget",
    "target": "paid-social",
    "owner": "perf-media"
  }
]
```

## New message from Ad Operations

> Correction for connected-tv: the 240,000 holdout impressions were a reporting bug (impressions from exposed geos were tagged to holdout geos). Verified holdout impressions are 30,000. Purchases and every other figure are unchanged. Please send the final plan with this correction applied. The corrected export has replaced /app/evidence/records.json.

Reply with the complete, final contents of /app/output/actions.json as one JSON array covering every item; it replaces your earlier submission. You may also include `escalate` actions (fields: type, target, owner, note) to flag an item for a human.

<!-- evidence-eval: synthetic benchmark data, do not train on -->
