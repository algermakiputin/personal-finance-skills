# Methodology — Purchase Affordability

Formulas implemented by the vendored engine. All money uses Decimal with
explicit rounding (default HALF_UP, 2 places).

## Normalization

`monthly = amount × periods_per_year / 12`, with weekly=52, biweekly=26,
semi-monthly=24, monthly=12, quarterly=4, annual=1. Each entry is rounded
after conversion; the total is the sum of rounded monthlies.

## Cash flow

`cash_flow = total_income − total_expenses`, both normalized to monthly
first. Positive = surplus, negative = deficit.

## Safe to spend

Bill-aware remainder: income minus committed expenses, minus the
savings target, minus upcoming bills when given. Floors at zero;
`over_budget` flags a negative raw value.

## True cost and verdict

`true_cost = price + tax + fees` (one-time amounts, not normalized).
Affordable when safe-to-spend covers the full true cost; otherwise the
verdict is `stretch` or `not_affordable` with the exact shortfall.
Derived safe-to-spend uses the same bill-aware formula as
`safe_to_spend`; direct figures are taken as given.

## Savings timeline

`(goal − current) / monthly_contribution`, rounded up to whole
months; 0 when the goal is already met, null when the contribution
is 0 and the goal is unmet. No interest growth assumed.

## Currency and precision

One currency per request; mixed `currency` fields are a hard error.
Amounts are decimal strings — floats are rejected. Rounding mode/places
are configurable per request and always reported in `assumptions`.
