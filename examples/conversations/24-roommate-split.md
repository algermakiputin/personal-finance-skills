# Example: Roommate Split (USD)

> All people, figures, and labels below are **fictional data** for
> demonstration only. Figures are real `household_split` outputs.

**User:** Three roommates — Jo, Kim, Lee. Rent $1,800 split by room
size (Jo's room is biggest): weights 3, 2, 1. Power $120 split
evenly as exact $40 amounts.

**Assistant:** I'll run the split. *(calls `household_split` with
currency USD)*

Rent by shares: Jo **$900.00**, Kim **$600.00**, Lee **$300.00**.
Power custom: **$40.00** each. Totals: Jo **$940.00**, Kim **$640.00**,
Lee **$340.00**. Assumptions: custom amounts must sum exactly to the
expense, and each expense can use its own method. Next step: write the
room weights down once so next month's split takes seconds.

**User:** Lee moved out — just Jo and Kim now?

**Assistant:** Tell me the new room arrangement (same weights or a new
deal?) and I'll re-run the split for two.
