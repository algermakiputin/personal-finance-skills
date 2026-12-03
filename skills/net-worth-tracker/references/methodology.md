# Methodology — Net Worth Tracker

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

## Net worth

Assets minus liabilities per currency from a workspace (non-negative
accounts as assets; overdrawn accounts plus ledger debts as
liabilities) or from plain asset/debt lists. Without a declared
currency, each code is reported separately and the result currency
is MULTI — codes are never converted or mixed. A declared currency
enforces one code everywhere.

## Snapshot deltas

Snapshots (`{as_of, assets_total, debts_total, currency}`) chain
into same-currency deltas in date order: `change` plus `change_pct`
(null when the earlier point is 0). Each snapshot carries its own
currency; the per-snapshot currency guard means a snapshot never
converts into another code's chain.

## Period comparison

Deltas are `period_b − period_a` per currency and per category
(label, currency). Categories flag `spike`/`drop` past
`outlier_threshold` (default 50%), or `new`/`gone` when one side is
zero; moves under `min_delta` (default 5.00) never flag. `pct` is null
when period A is 0.

## Currency and precision

One currency per request; mixed `currency` fields are a hard error.
Amounts are decimal strings — floats are rejected. Rounding mode/places
are configurable per request and always reported in `assumptions`.
