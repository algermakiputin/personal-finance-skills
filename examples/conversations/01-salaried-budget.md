# Example: Salaried Budget (USD)

> All people, figures, and labels below are **fictional data** for
> demonstration only.

**User:** I earn $3,200/month after tax. Rent $1,100, groceries $420,
transport $180, utilities $140, subscriptions $45, dining $220, misc
$345. Am I overspending?

**Assistant:** I'll run your cash flow and a 50/30/20 budget. *(calls
`cash_flow`, `budget_allocation` with currency USD)*

Your cash flow is **+$750/mo** — income $3,200.00, expenses $2,450.00.
A 50/30/20 split gives needs $1,600.00, wants $960.00, savings $640.00.
Your actual wants (~$600) fit; the gap is $640 of savings capacity vs
whatever you save now. Assumptions: figures normalized to monthly;
savings absorbs rounding. Next step: automate savings on payday.

**User:** I only save $400. What's my savings rate?

**Assistant:** *(calls `savings_rate`)* **0.13 (13%)** — $400 of $3,200.
Common guidance is 20%; your budget has $240/mo of headroom to get there.
