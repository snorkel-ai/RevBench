# Check sample ratio before shipping (variant)

Three web experiments finished. Decide which to ship and flag any whose results cannot be trusted.

**One-fact change from the base task:** exp-checkout-v2 treatment users 11000 -> 10060, so the split matches the plan.

**Why it matters:** Sample ratio mismatch checks are a standard guardrail in online experimentation; a broken split can create a large spurious lift.

Graded deterministically: action-set F1, zeroed by critical errors (ship, srm_incident).
