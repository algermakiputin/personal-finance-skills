# Methodology — Gaming Hobby Finance

Formulas implemented by the vendored engine. All money uses Decimal with
explicit rounding (default HALF_UP, 2 places).

## Normalization

`monthly = amount × periods_per_year / 12`, with weekly=52, biweekly=26,
semi-monthly=24, monthly=12, quarterly=4, annual=1. Each entry is rounded
after conversion; the total is the sum of rounded monthlies.

## Cash flow

`cash_flow = total_income − total_expenses`, both normalized to monthly
first. Positive = surplus, negative = deficit.

## Safe-to-spend

`safe_to_spend = income − committed − savings_target − upcoming_bills`,
floored at 0. `over_budget=true` when the raw value is negative.
Upcoming bills are scheduled one-time amounts reserved in full — never
frequency-normalized. Scope it to play money by passing the hobby
budget as income and hobby commitments as committed expenses.

## True cost (affordability)

`true_cost = price + tax + fees`. Tax is a fraction (`tax_rate`, e.g.
`"0.0825"` for 8.25%) or a flat `tax_amount` — never both, and a rate
≥ 1 is rejected as a bare percent. The verdict is `affordable` when
safe-to-spend covers the full true cost, else `not_affordable` with a
`shortfall`. Safe-to-spend may be passed directly or derived from an
income block with the same bill-aware formula.

## Envelopes

Per envelope: `remaining = planned − spent`. Status is `on_track`,
`exact`, or `overspent` (negative remaining). Rollover rules: `carry`
rolls the full unused amount forward, `reset` expires it, `cap` rolls
forward up to `cap`. Overspent envelopes carry nothing forward;
`next_planned = planned + rollover_amount`. Overall status is
`overspent` when any envelope is overspent, else `balanced`.

## Savings timeline

`months = ceil((goal − current) / monthly_contribution)`; 0 when the goal
is already met; null when the contribution is 0 and the goal is unmet.
No interest growth is assumed (contributions only).

## Currency and precision

One currency per request; mixed `currency` fields are a hard error.
Amounts are decimal strings — floats are rejected. Rounding mode/places
are configurable per request and always reported in `assumptions`.
