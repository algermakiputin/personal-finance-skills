# Methodology — Debt Payoff Planner

Conventions implemented by the vendored engine (universal calculator
convention; real issuers often compound daily on average daily balance,
so monthly figures slightly understate true cost).

## Interest accrual

`monthly_interest = balance × APR / 12`, rounded to cents, accrued first;
the payment is applied after accrual. APR is a fraction (`0.1999`), never
a bare percent. Missing APR is an error — never default it to 0.

## Ordering (fixed for the whole run)

- Snowball: starting balance ascending (smallest first).
- Avalanche: APR descending; ties broken by balance ascending.
- Avalanche ordering uses the standard APR even when a promo rate is active.

## Monthly budget (rollover invariant)

`monthly_budget = Σ original minimums + extra_payment`, held constant
until the last debt clears. Freed minimums roll into the priority target
(the "waterfall"). The final month pays only the amount owed.

## Schedule loop

1. Accrue interest on all open debts.
2. Pay minimums everywhere (capped at balance owed).
3. Send the leftover budget to the highest-priority open debt.
4. A debt whose payment ≤ its monthly interest while holding the full
   waterfall is `non_amortizing`: the run stops honestly with a
   `failure_reason`. Cap: 1200 months.

## Comparison

`debt_compare` runs both strategies on identical inputs and budget;
`lower_interest_strategy` compares total interest only (avalanche usually
wins on interest; snowball usually wins first-payoff momentum).

## Promo and variable rates

Promo APR applies for the first `promo_months` simulated months, then the
standard APR. Variable rates cannot be projected as fixed — re-run when
the rate changes and say so in the report.

## Currency and precision

One currency per request; mixed currencies are a hard error. Decimal math
with explicit rounding (default HALF_UP, 2 places); per-request rounding
is reported in `assumptions`.
