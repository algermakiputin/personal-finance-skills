# Example: Net Worth Review (USD)

> All people, figures, and labels below are **fictional data** for
> demonstration only. Figures are real `net_worth` outputs.

**User:** What's my net worth? Checking $3,200, savings $6,000, and I
owe $900 on Card A.

**Assistant:** I'll snapshot it. *(calls `net_worth` with currency USD)*

Assets **$9,200.00** (Checking $3,200.00 + Savings $6,000.00),
liabilities **$900.00** (Card A), net worth **$8,300.00**.
Assumptions: net worth is per currency with no conversion; snapshots
would extend a dated delta series. Next step: re-run this monthly and
watch the deltas — the trend matters more than any single number.

**User:** Should I count my car?

**Assistant:** Only if you want to track it: add it as an asset with
your best estimate of its value, and note the estimate alongside the
engine figures.
