# Example: Freelancer Irregular Income (PHP)

> All people, figures, and labels below are **fictional data** for
> demonstration only.

**User:** Freelancer ako, iba-iba ang kita. Last quarter I made ₱180,000
total. Monthly expenses ko ₱38,000. Kaya ba?

**Assistant:** I'll normalize your quarterly income to monthly and check
cash flow. *(calls `cash_flow` with income ₱180,000 quarterly,
expenses ₱38,000 monthly, currency PHP)*

Monthly income ≈ **₱60,000.00** (180,000 / 3) vs expenses ₱38,000.00 →
cash flow **+₱22,000.00**. Assumptions: quarterly income spread evenly;
real months will vary. For irregular income, budget off your *lowest*
recent month, not the average. Next step: on every payout, move 30% to
savings first (pay-yourself-first), then spend from the rest.

**User:** Paano kung ₱25,000 lang ang isang buwan?

**Assistant:** *(calls `safe_to_spend`: income ₱25,000, committed
₱38,000)* Raw safe-to-spend is −₱13,000 → floored at **₱0.00** with
`over_budget=true`. That month you'd draw ₱13,000 from buffer — which is
exactly what the 30% rule builds. No shame in a red month; the system
absorbs it.
