# Fallback Formulas — Expense Analyzer

Use ONLY when code execution is unavailable. Label every figure
**ESTIMATE**, show the arithmetic, and recommend re-running with the
engine. Keep precision to whole cents; never round money owed down.

## Normalize to monthly

- weekly × 52 / 12 (≈ ×4.3333), biweekly × 26 / 12 (≈ ×2.1667),
  semi-monthly × 24 / 12 (= ×2), quarterly / 3, annual / 12.

## Core formulas

- cash flow = monthly income − monthly expenses
- period delta = this month − last month; pct = delta / last month
  (flag moves over ~50% when the delta exceeds ~5.00)
- savings rate = savings / income; DTI = debt payments / income;
  coverage months = emergency savings / monthly essentials
- net worth = assets − liabilities (per currency, never mixed)
- recurring guess: 3+ same-description charges on a roughly regular
  cadence; confirm timing from dates, not amounts

## Worked micro-example (ESTIMATES)

Fun spending $40 last month, $210 this month.
delta = 210 − 40 = **$170 ESTIMATE**;
pct = 170 / 40 = **4.25 (425%) ESTIMATE — spike**.
Assets $10,200, card debt $1,800:
net worth = 10200 − 1800 = **$8,400 ESTIMATE**.

## Limits

Fallback mode cannot validate inputs like the engine does. Refuse
multi-currency math, state all assumptions, and never declare a
subscription recurring from amounts alone — timing regularity decides.
