# Fallback Formulas — Budget Planner

Use ONLY when code execution is unavailable. Label every figure
**ESTIMATE**, show the arithmetic, and recommend re-running with the
engine. Keep precision to whole cents; never round money owed down.

## Normalize to monthly

- weekly × 52 / 12 (≈ ×4.3333), biweekly × 26 / 12 (≈ ×2.1667),
  semi-monthly × 24 / 12 (= ×2), quarterly / 3, annual / 12.

## Core formulas

- cash flow = monthly income − monthly expenses
- 50/30/20: needs = pay × 0.50, wants = pay × 0.30, savings = pay × 0.20
- envelope remaining = planned − spent (negative = overspent)
- carry: next planned = planned + remaining; reset: next = planned;
  capped: next = planned + min(remaining, cap)
- equal split = total / members; proportional = total × income / all
  incomes; last share absorbs rounding so shares sum exactly
- safe-to-spend = income − committed − savings target − upcoming bills
  (floor 0)

## Worked micro-example (ESTIMATES)

Envelopes: Groceries planned $500, spent $320, carry.
remaining = 500 − 320 = **$180 ESTIMATE**;
next planned = 500 + 180 = **$680 ESTIMATE**.
Rent $1,300 split proportionally on incomes $4,000 / $2,500:
A = 1300 × 4000/6500 = **$800 ESTIMATE**,
B = 1300 − 800 = **$500 ESTIMATE**.

## Limits

Fallback mode cannot validate inputs like the engine does. Refuse
multi-currency math, state all assumptions, and cap schedules/timelines
at 120 periods to avoid runaway estimates.
