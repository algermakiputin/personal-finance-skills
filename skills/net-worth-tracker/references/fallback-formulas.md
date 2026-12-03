# Fallback Formulas — Net Worth Tracker

Use ONLY when code execution is unavailable. Label every figure
**ESTIMATE**, show the arithmetic, and recommend re-running with the
engine. Keep precision to whole cents; never round money owed down.

## Core formulas

- net worth = total assets − total liabilities, PER CURRENCY —
  never convert one code into another
- snapshot delta = later net worth − earlier net worth (same
  currency, date order)
- change pct = delta / earlier net worth (null when earlier is 0)
- mixed currencies stay side by side; the report is MULTI

## Worked micro-example (ESTIMATES)

Assets $13,300.00, debts $2,300.00 → net worth = 13300 − 2300 =
**$11,000.00 ESTIMATE**. Prior snapshot $9,500.00 → delta
**$1,500.00 ESTIMATE** (+0.16 ESTIMATE). A EUR account beside a
USD one is reported per code, never merged.

## Limits

Fallback mode cannot validate inputs like the engine does. Refuse
multi-currency math that converts, state all assumptions, never
invent snapshots to smooth the trend, and cap schedules at 120
periods to avoid runaway estimates.
