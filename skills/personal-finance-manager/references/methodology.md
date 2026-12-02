# Methodology — Personal Finance Manager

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

## Debt-to-income (DTI)

`DTI = monthly_debt_payments / gross_monthly_income` — the back-end ratio.
Housing-only (front-end) ratio is out of scope.

## Emergency coverage

`coverage_months = emergency_savings / monthly_essential_expenses`.
Common guidance targets 3–6 months of essentials; guidance is not advice.

## Budget allocation

- `fifty_thirty_twenty`: needs=50%, wants=30%, savings=20% of take-home
  pay; savings absorbs the rounding remainder so buckets sum exactly.
- `zero_based`: every peso/dollar/euro assigned; `income − plan =
  _unassigned`, target 0.
- `pay_yourself_first`: savings moved on payday; `spendable = income −
  savings_target`.

## Safe-to-spend

`safe_to_spend = income − committed − savings_target`, floored at 0.
`over_budget=true` when the raw value is negative.

## Savings timeline

`months = ceil((goal − current) / monthly_contribution)`; 0 when the goal
is already met; null when the contribution is 0 and the goal is unmet.
No interest growth is assumed (contributions only).

## Currency and precision

One currency per request; mixed `currency` fields are a hard error.
Amounts are decimal strings — floats are rejected. Rounding mode/places
are configurable per request and always reported in `assumptions`.
