# Example: First Snapshot (USD)

> All people, figures, and labels below are **fictional data** for
> demonstration only. Figures are real `net_worth` outputs.

**User:** What's my net worth? Checking $4,200, savings $9,100,
Card A owes $2,300.

**Assistant:** I'll total it per currency. *(calls `net_worth`)*

Assets **$13,300.00** minus debts **$2,300.00** = net worth
**$11,000.00**. Assumptions: per currency, never converted;
workspace mode would count non-negative accounts as assets.
Next step: log this as your first dated snapshot so next
quarter has something to compare against.

**User:** Is $11,000 good?

**Assistant:** It's a starting line, not a grade — the trend from
here is what matters. Same-day snapshots each quarter will show
whether it's growing and by how much.
