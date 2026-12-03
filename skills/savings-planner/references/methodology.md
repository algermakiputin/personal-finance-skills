# Methodology — Savings Planner

Formulas implemented by the vendored engine. All money uses Decimal with
explicit rounding (default HALF_UP, 2 places).

## Normalization

`monthly = amount × periods_per_year / 12`, with weekly=52, biweekly=26,
semi-monthly=24, monthly=12, quarterly=4, annual=1. Each entry is rounded
after conversion; the total is the sum of rounded monthlies.

## Cash flow

`cash_flow = total_income − total_expenses`, both normalized to monthly
first. Positive = surplus, negative = deficit.

## Savings rate

`savings_rate = savings / total_income` (null when income is 0).

## Savings timeline

`months = ceil((goal − current) / monthly_contribution)`; 0 when the goal
is already met; null when the contribution is 0 and the goal is unmet.
No interest growth is assumed (contributions only).

## Goal allocation

One pool funds goals in priority order (lower first; unprioritized last
in listed order): minimums first, then remaining need in the same order.
Allocations never exceed remaining need; leftovers stay `unallocated`.
Status: `funded` (all goals fully funded), `partial`, or `underfunded`
(even the minimums do not fit).

## Emergency coverage

`coverage_months = emergency_savings / monthly_essential_expenses`.
Common guidance targets 3–6 months of essentials; guidance is not advice.

## Emergency tiers

Tiers are 1 month (`starter`), 3 months (`covered`), 6 months
(`resilient`) of essential spending. Each tier reports target,
remaining, and `months_to_fill` at the monthly contribution (rounded
up; null when the contribution is 0 and the tier is unmet). No
interest growth is assumed.

## Currency and precision

One currency per request; mixed `currency` fields are a hard error.
Amounts are decimal strings — floats are rejected. Rounding mode/places
are configurable per request and always reported in `assumptions`.
