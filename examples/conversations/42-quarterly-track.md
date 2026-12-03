# Example: Quarterly Track (USD)

> All people, figures, and labels below are **fictional data** for
> demonstration only. Figures are real `net_worth` outputs.

**User:** Track my quarter: July snapshot was $12,000 assets /
$2,500 debts, October is $13,300 / $2,300. Same accounts as before.

**Assistant:** I'll chain the snapshots. *(calls `net_worth` with
both snapshots)*

October net worth is **$11,000.00** ($13,300.00 − $2,300.00), up
from $9,500.00 in July — delta **$1,500.00** (+0.16).
Assumptions: deltas chain same-currency snapshots in date order;
change percent is null when the earlier point is 0. The gain came
from steady saving plus a smaller card balance.

**User:** I also opened a EUR account with 1000 in it. Fold it in?

**Assistant:** It stays on its own chain: USD and EUR lines are
reported side by side (MULTI), never converted into each other.
Give me the EUR debts, if any, and I'll log that snapshot too.
