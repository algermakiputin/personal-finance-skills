# Fallback Formulas — Household Finance

Use ONLY when code execution is unavailable. Label every figure
**ESTIMATE**, show the arithmetic, and recommend re-running with the
engine. Keep precision to whole cents; never round money owed down.

## Normalize to monthly

- weekly × 52 / 12 (≈ ×4.3333), biweekly × 26 / 12 (≈ ×2.1667),
  semi-monthly × 24 / 12 (= ×2), quarterly / 3, annual / 12.

## Core formulas

- cash flow = monthly income − monthly expenses
- equal split = expense total / member count (last member absorbs
  rounding so shares sum exactly)
- proportional split = total × member income / combined income
- shares split = total × member weight / combined weights
- custom split = exact agreed amounts; must sum to the total
- envelope remaining = planned − spent

## Worked micro-example (ESTIMATES)

Rent $1,500, Ana earns $4,000, Ben earns $2,000, proportional split.
Combined = 4000 + 2000 = $6,000. Ana = 1500 × 4000 / 6000 =
**$1,000.00 ESTIMATE**; Ben = 1500 × 2000 / 6000 = **$500.00
ESTIMATE**. Sum check: 1000 + 500 = $1,500.

## Limits

Fallback mode cannot validate inputs like the engine does. Refuse
multi-currency math, state all assumptions, confirm the split method
per expense before estimating, and cap schedules at 120 periods to
avoid runaway estimates.
