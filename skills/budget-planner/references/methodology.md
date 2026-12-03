# Methodology — Budget Planner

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

## Budget allocation

- `fifty_thirty_twenty`: needs=50%, wants=30%, savings=20% of take-home
  pay; savings absorbs the rounding remainder so buckets sum exactly.
- `zero_based`: every unit assigned; `income − plan = _unassigned`,
  target 0.
- `pay_yourself_first`: savings moved on payday; `spendable = income −
  savings_target`.

## Envelopes

Per envelope: `remaining = planned − spent`. Status is `on_track`,
`exact`, or `overspent` (negative remaining). Rollover rules: `carry`
rolls the full unused amount forward, `reset` expires it, `cap` rolls
forward up to `cap`. Overspent envelopes carry nothing forward;
`next_planned = planned + rollover_amount`. Overall status is
`overspent` when any envelope is overspent, else `balanced`.

## Household splits

- `equal`: total / members; the last member absorbs rounding.
- `proportional`: weighted by monthly-equivalent income.
- `shares`: weighted by an explicit weight list.
- `custom`: exact per-member amounts, which must sum to the total.
Each expense can override the request-level method.

## Safe-to-spend

`safe_to_spend = income − committed − savings_target − upcoming_bills`,
floored at 0. `over_budget=true` when the raw value is negative.
Upcoming bills are one-time amounts reserved in full.

## Currency and precision

One currency per request; mixed `currency` fields are a hard error.
Amounts are decimal strings — floats are rejected. Rounding mode/places
are configurable per request and always reported in `assumptions`.
