# Methodology — Financial Health Check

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

## Debt-to-income

`dti = monthly_debt_payments / gross_monthly_income` (null when income
is 0). Lower is better.

## Emergency coverage

`coverage_months = emergency_savings / monthly_essential_expenses`
(null when essentials are 0). Common guidance targets 3–6 months of
essentials; guidance is not advice.

## Health bundle

One call composing `savings_rate`, `debt_to_income`, and
`emergency_coverage` on a single currency, each with a plain-language
band: savings strong (20%+) / building (10–20%) / starting (3–10%) /
foundations (under 3%); DTI low (≤20%) / manageable (20–36%) / high
(>36%); coverage resilient (6+ mo) / covered (3–6 mo) / starter (1–3
mo) / building (under 1 mo). Null ratios report band `unknown`.
Bands are educational rules of thumb, never diagnoses.

## Net worth

Workspace mode: non-negative accounts are assets; overdrawn accounts
plus ledger debts are liabilities. Pure mode takes `{assets, debts}`
lists. Snapshots extend a per-currency delta series in date order.
`net_worth = assets − liabilities` per currency, never converted.

## Currency and precision

One currency per request; mixed `currency` fields are a hard error.
Amounts are decimal strings — floats are rejected. Rounding mode/places
are configurable per request and always reported in `assumptions`.
