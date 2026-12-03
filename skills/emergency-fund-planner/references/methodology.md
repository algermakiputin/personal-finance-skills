# Methodology — Emergency Fund Planner

Formulas implemented by the vendored engine. All money uses Decimal with
explicit rounding (default HALF_UP, 2 places).

## Normalization

`monthly = amount × periods_per_year / 12`, with weekly=52, biweekly=26,
semi-monthly=24, monthly=12, quarterly=4, annual=1. Each entry is rounded
after conversion; the total is the sum of rounded monthlies.

## Cash flow

`cash_flow = total_income − total_expenses`, both normalized to monthly
first. Positive = surplus, negative = deficit.

## Emergency coverage

`coverage = emergency_savings / monthly_essential_expenses`, in
months (2dp). Common guidance targets 3–6 months; guidance is not
advice.

## Emergency tiers

Tiers are 1 month (`starter`), 3 months (`covered`), and 6 months
(`resilient`) of monthly essentials. Each tier reports its target,
remaining amount, and months to fill at the monthly contribution
(rounded up; null when the contribution is 0 and the tier is unmet).
No interest growth is assumed. `current_tier` / `next_tier` name
where the buffer stands; status is `resilient`, `on_track`, or
`stalled` (no contribution while a tier is unmet).

## Savings timeline

`(goal − current) / monthly_contribution`, rounded up to whole
months; 0 when the goal is already met, null when the contribution
is 0 and the goal is unmet. No interest growth assumed.

## Currency and precision

One currency per request; mixed `currency` fields are a hard error.
Amounts are decimal strings — floats are rejected. Rounding mode/places
are configurable per request and always reported in `assumptions`.
