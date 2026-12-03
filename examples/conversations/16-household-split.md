# Example: Household Split (USD)

> All people, figures, and labels below are **fictional data** for
> demonstration only. Figures are real `household_split` outputs.

**User:** My roommate and I split rent $1,300 by income (I earn $4,000,
they earn $2,500) and utilities $160 evenly. What do we each owe?

**Assistant:** I'll split both bills. *(calls `household_split` with
currency USD)*

Rent (proportional): you owe **$800.00**, your roommate owes
**$500.00**. Utilities (equal): **$80.00** each. Totals: you
**$880.00**, roommate **$580.00**. Assumptions: proportional splits
use the monthly incomes as given; the last share absorbs rounding so
shares sum exactly. Next step: set up two recurring transfers so the
split happens without a monthly negotiation.

**User:** What if utilities were proportional too?

**Assistant:** Then you'd pay about $98.46 and your roommate $61.54 —
but you asked for equal, so $80/$80 stands. Say the word and I'll
re-run it proportionally.
