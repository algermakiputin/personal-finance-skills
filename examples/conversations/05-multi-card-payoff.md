# Example: Multi-Card Payoff (USD)

> All people, figures, and labels below are **fictional data** for
> demonstration only.

**User:** 3 cards: Store $1,200 @ 24.99% min $35; Visa $4,800 @ 19.99%
min $120; MC $2,600 @ 22.49% min $65. I have $250 extra. Avalanche?

**Assistant:** *(calls `debt_simulate` strategy avalanche, extra $250,
currency USD)*

Avalanche order: Store (24.99%) → MC (22.49%) → Visa (19.99%). Monthly
budget $470.00. Result: **paid off in 23 months, $1,826.62 total
interest.** Assumptions: interest = balance × APR / 12 accrued then
paid; budget constant; final month pays only what's owed. Wins: Store
clears month 5, MC month 13, Visa month 23.

**User:** What if I can only do $100 extra?

**Assistant:** *(re-runs with extra $100)* Budget $320/mo → payoff in
**37 months, $3,091.07 interest**. Same order. The extra $150/mo saves
~14 months and ~$1,264 — worth it if your cash flow allows.
