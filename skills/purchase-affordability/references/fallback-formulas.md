# Fallback Formulas — Purchase Affordability

Use ONLY when code execution is unavailable. Label every figure
**ESTIMATE**, show the arithmetic, and recommend re-running with the
engine. Keep precision to whole cents; never round money owed down.

## Core formulas

- true cost = price + tax + all fees (one-time amounts)
- verdict by hand: safe-to-spend covers it = affordable, close
  but short = stretch, clearly short = not affordable
- shortfall = true cost − safe-to-spend
- save-up months = (true cost − saved) / monthly set-aside,
  rounded UP

## Worked micro-example (ESTIMATES)

Price $899.00 + 8% tax ($71.92) + $19.00 shipping = **$989.92
ESTIMATE** true cost. Against $500.00 safe-to-spend → not
affordable, shortfall **$489.92 ESTIMATE**. With $200.00 saved
and $150.00/month: (989.92 − 200) / 150 → **6 months ESTIMATE**.

## Limits

Fallback mode cannot validate inputs like the engine does. Refuse
multi-currency math, state all assumptions, assume no interest
growth, and cap schedules at 120 periods to avoid runaway
estimates.
