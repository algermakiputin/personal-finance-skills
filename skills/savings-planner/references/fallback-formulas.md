# Fallback Formulas — Savings Planner

Use ONLY when code execution is unavailable. Label every figure
**ESTIMATE**, show the arithmetic, and recommend re-running with the
engine. Keep precision to whole cents; never round money owed down.

## Normalize to monthly

- weekly × 52 / 12 (≈ ×4.3333), biweekly × 26 / 12 (≈ ×2.1667),
  semi-monthly × 24 / 12 (= ×2), quarterly / 3, annual / 12.

## Core formulas

- cash flow = monthly income − monthly expenses
- savings rate = monthly savings / monthly income
- months to goal = (goal − current) / monthly contribution, round UP
  (0 when met; undefined when contribution is 0 and goal unmet)
- goal allocation: fund minimums in priority order first, then remaining
  need in the same order; leftovers stay unallocated
- emergency months = emergency savings / monthly essentials
- tier targets = essentials × 1 / × 3 / × 6

## Worked micro-example (ESTIMATES)

Essentials $2,200/mo; saved $1,500; contributing $400/mo.
Starter tier = 2200 × 1 = **$2,200 ESTIMATE**;
remaining = 2200 − 1500 = $700;
months = 700 / 400 = 1.75, round up = **2 months ESTIMATE**.

## Limits

Fallback mode cannot validate inputs like the engine does. Refuse
multi-currency math, state all assumptions, assume no interest growth,
and cap schedules/timelines at 120 periods to avoid runaway estimates.
