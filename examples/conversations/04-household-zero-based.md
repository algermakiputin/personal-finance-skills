# Example: Household Zero-Based (GBP)

> All people, figures, and labels below are **fictional data** for
> demonstration only.

**User:** Joint take-home £4,600/mo. Help us zero-base it: mortgage
£1,400, childcare £800, groceries £550, utilities £260, transport £220,
insurance £120, fun £300, rest to savings?

**Assistant:** *(calls `budget_allocation` method zero_based with the
plan, currency GBP)*

Assigned £3,650.00 of £4,600.00 → **£950.00 unassigned** — that's your
savings line. Final plan: savings £950 (20.7%), fun £300, everything
above covered, unassigned £0.00. Assumptions: zero-based target is 0
unassigned. Next step: give the £950 a job (emergency top-up vs extra
mortgage overpayment) before the month starts.

**User:** What's our DTI? Mortgage £1,400 + car £210, gross £5,800.

**Assistant:** *(calls `dti`)* (£1,400 + £210) / £5,800 = **0.28 (28%)**.
Back-end ratio; housing-only would be 24%.
