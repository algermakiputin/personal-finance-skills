# Fallback Formulas — Personal Finance Manager

Use ONLY when code execution is unavailable. Label every figure
**ESTIMATE**, show the arithmetic, and recommend re-running with the
engine. Keep precision to whole cents; never round money owed down.

## Normalize to monthly

- weekly × 52 / 12 (≈ ×4.3333), biweekly × 26 / 12 (≈ ×2.1667),
  semi-monthly × 24 / 12 (= ×2), quarterly / 3, annual / 12.

## Core formulas

- cash flow = monthly income − monthly expenses
- savings rate = monthly savings / monthly income
- DTI = monthly debt payments / gross monthly income
- emergency months = emergency savings / monthly essentials
- 50/30/20: needs = pay × 0.50, wants = pay × 0.30, savings = pay × 0.20
- safe-to-spend = income − committed − savings target (floor 0)
- months to goal = (goal − current) / monthly contribution, round UP

## Worked micro-example (ESTIMATES)

Income $3,200/mo; expenses $2,450/mo; savings $400/mo.
cash flow = 3200 − 2450 = **$750 ESTIMATE**.
savings rate = 400 / 3200 = **0.13 (13%) ESTIMATE**.
Emergency fund $5,000, essentials $1,800/mo:
coverage = 5000 / 1800 = **2.78 months ESTIMATE**.

## Limits

Fallback mode cannot validate inputs like the engine does. Refuse
multi-currency math, state all assumptions, and cap schedules/timelines
at 120 periods to avoid runaway estimates.
