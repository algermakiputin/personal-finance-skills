# Fallback Formulas — Safe To Spend

Use ONLY when code execution is unavailable. Label every figure
**ESTIMATE**, show the arithmetic, and recommend re-running with the
engine. Keep precision to whole cents; never round money owed down.

## Normalize to monthly

- weekly × 52 / 12 (≈ ×4.3333), biweekly × 26 / 12 (≈ ×2.1667),
  semi-monthly × 24 / 12 (= ×2), quarterly / 3, annual / 12.

## Core formulas

- cash flow = monthly income − monthly expenses
- safe-to-spend = income − committed − savings target − upcoming bills
  (floor 0; negative raw = over budget)
- true cost = price + tax + fees; tax = price × rate (rate is a
  fraction: 8.25% = 0.0825)
- affordable when safe-to-spend covers the full true cost, else
  shortfall = true cost − safe-to-spend

## Worked micro-example (ESTIMATES)

Income $3,200; committed $1,900; savings target $400; bills $225.
safe-to-spend = 3200 − 1900 − 400 − 225 = **$675 ESTIMATE**.
Price $899 + 8.25% tax + $25 shipping:
tax = 899 × 0.0825 = $74.17;
true cost = 899 + 74.17 + 25 = **$998.17 ESTIMATE**;
shortfall = 998.17 − 675 = **$323.17 ESTIMATE — not affordable**.

## Limits

Fallback mode cannot validate inputs like the engine does. Refuse
multi-currency math, state all assumptions, and never give a verdict
without reserving every known upcoming bill first.
