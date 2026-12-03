# Fallback Formulas — Financial Year Review

Use ONLY when code execution is unavailable. Label every figure
**ESTIMATE**, show the arithmetic, and recommend re-running with the
engine. Keep precision to whole cents; never round money owed down.

## Sum the year

- annual income = sum of the 12 monthly incomes
- annual expenses = sum of the 12 monthly expenses
- savings rate = (income − expenses) / income (4 decimals)

## Core formulas

- month delta = later month − earlier month per category; flag
  moves over ~50% (and over $5) as spike/drop by hand
- best month = highest savings rate; worst = lowest
- rhythm by hand: count check-ins in the last 7/30 days from the
  review log; a quiet stretch reads as resting, never failure

## Worked micro-example (ESTIMATES)

2026 income $48,000.00, expenses $23,300.00 → savings rate =
(48000 − 23300) / 48000 = **0.5146 ESTIMATE**. Food $400.00 in
November, $900.00 in December → delta **$500.00 ESTIMATE**
(+125% → spike flag ESTIMATE).

## Limits

Fallback mode cannot validate inputs like the engine does. Refuse
multi-currency math, state all assumptions, never invent months
with no data, and cap schedules at 120 periods to avoid runaway
estimates.
