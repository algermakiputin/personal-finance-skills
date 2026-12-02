# Fallback Formulas — Debt Payoff Planner

Use ONLY when code execution is unavailable. Label every figure
**ESTIMATE**, show the arithmetic, and recommend re-running with the
engine. Never invent a debt-free date; if payments may not cover
interest, say the payoff is UNCERTAIN and refer to counseling options.

## Monthly interest check (always do this first)

`interest ≈ balance × APR / 12`.

- APR 19.99% on $4,800: 4800 × 0.1999 / 12 ≈ **$79.96 ESTIMATE**.
- If minimum ≤ interest, the debt does not amortize: STOP and report
  honestly instead of projecting a payoff.

## Ordering

- Snowball: smallest balance first. Avalanche: highest APR first.
- Budget = Σ minimums + extra, held constant each month.

## Rough payoff estimate (interest-free lower bound + warning)

`months ≥ balance / monthly_payment_to_that_debt`, rounded UP, then add:
"interest will extend this; true payoff needs the engine."

Example (ESTIMATES): Card A $1,200 @ 24.99% min $35; Card B $4,800 @
19.99% min $120; extra $200. Snowball targets A first with $355/mo:
1200 / 355 = 3.4 → 4 months lower bound + interest drag. State the
assumption that minimums cover interest ($24.99 and $79.96 first month).

## What fallback cannot do

No full amortization schedules, no promo-month modeling beyond the first
rate change, no multi-currency math. Cap hand estimates at 60 periods.
