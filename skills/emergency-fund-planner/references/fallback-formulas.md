# Fallback Formulas — Emergency Fund Planner

Use ONLY when code execution is unavailable. Label every figure
**ESTIMATE**, show the arithmetic, and recommend re-running with the
engine. Keep precision to whole cents; never round money owed down.

## Core formulas

- tier targets = monthly essentials × 1 (starter), × 3 (covered),
  × 6 (resilient)
- coverage months = current savings / monthly essentials
- months to fill = remaining / monthly contribution, rounded UP
  (null when the contribution is 0 and the tier is unmet)

## Worked micro-example (ESTIMATES)

Essentials $2,500.00 → targets **$2,500.00 / $7,500.00 /
$15,000.00 ESTIMATE**. Saved $1,200.00 → coverage = 1200 / 2500
= **0.48 months ESTIMATE**; starter remaining $1,300.00 fills in
1300 / 300 → **5 months ESTIMATE** at $300.00/month.

## Limits

Fallback mode cannot validate inputs like the engine does. Refuse
multi-currency math, state all assumptions, assume no interest
growth, and cap schedules at 120 periods to avoid runaway
estimates.
