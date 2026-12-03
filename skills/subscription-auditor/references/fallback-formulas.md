# Fallback Formulas — Subscription Auditor

Use ONLY when code execution is unavailable. Label every figure
**ESTIMATE**, show the arithmetic, and recommend re-running with the
engine. Keep precision to whole cents; never round money owed down.

## Normalize to monthly

- weekly × 52 / 12 (≈ ×4.3333), biweekly × 26 / 12 (≈ ×2.1667),
  semi-monthly × 24 / 12 (= ×2), quarterly / 3, annual / 12.

## Core formulas

- cash flow = monthly income − monthly expenses
- yearly cost = monthly charge × 12; monthly equivalent = annual
  charge / 12
- recurring by hand: 3+ charges with similar gaps (each gap within
  ~25% of the median) and a median gap of 6–370 days
- next expected ≈ last charge date + median gap
- month delta = this month − last month per category

## Worked micro-example (ESTIMATES)

PixelPlay $9.99 on the 5th of Jul, Aug, Sep, Oct. Gaps ≈ 31 days
each → regular monthly. Yearly = 9.99 × 12 = **$119.88 ESTIMATE**.
Next expected ≈ Oct 5 + 31 days = **Nov 5 ESTIMATE**.

## Limits

Fallback mode cannot validate inputs like the engine does. Refuse
multi-currency math, state all assumptions, never guess at unclear
merchant names (ask), and cap schedules at 120 periods to avoid
runaway estimates.
