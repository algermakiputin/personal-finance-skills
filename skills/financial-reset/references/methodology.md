# Methodology — Financial Reset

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

## Reset plan (minimums-first triage)

Order: essentials, then every debt minimum, then buffer top-up to
target, then the savings target; whatever remains is extra. Status is
`stable` (extra left), `tight` (exactly covered), or `shortfall`
(income does not cover essentials + minimums). A shortfall pauses
savings and extras — the engine never invents income.

## Safe to spend

Bill-aware remainder: income minus committed expenses, minus the
savings target, minus upcoming bills when given. Floors at zero;
`over_budget` flags a negative raw value.

## Currency and precision

One currency per request; mixed `currency` fields are a hard error.
Amounts are decimal strings — floats are rejected. Rounding mode/places
are configurable per request and always reported in `assumptions`.
