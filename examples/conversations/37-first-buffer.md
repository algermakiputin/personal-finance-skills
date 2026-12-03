# Example: First Buffer Tier (USD)

> All people, figures, and labels below are **fictional data** for
> demonstration only. Figures are real `emergency_tiers` outputs.

**User:** I spend $2,500 a month on essentials, have $1,200 saved,
and can set aside $300 a month. How big a buffer do I need?

**Assistant:** I'll size the tiers from your essentials. *(calls
`emergency_tiers`)*

Three rungs: starter **$2,500.00** (remaining **$1,300.00**, 5
months), covered **$7,500.00** (remaining $6,300.00, 21 months),
resilient **$15,000.00** (remaining $13,800.00, 46 months).
Current tier **none**, next **starter**, status **on_track**.
Assumptions: tiers are 1/3/6 months of essentials; no interest
growth; months rounded up. Next step: automate the $300.00 on
payday — starter fills itself in 5 months.

**User:** Is 46 months for the top tier normal?

**Assistant:** Yes — resilient is six months of life, so it fills
slowly on purpose. Each funded rung already protects you; the top
is a direction, not a deadline.
