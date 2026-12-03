# Methodology — Financial Year Review

Formulas implemented by the vendored engine. All money uses Decimal with
explicit rounding (default HALF_UP, 2 places).

## Normalization

`monthly = amount × periods_per_year / 12`, with weekly=52, biweekly=26,
semi-monthly=24, monthly=12, quarterly=4, annual=1. Each entry is rounded
after conversion; the total is the sum of rounded monthlies.

## Cash flow

`cash_flow = total_income − total_expenses`, both normalized to monthly
first. Positive = surplus, negative = deficit.

## Annual rollup

Twelve `monthly_report` calls for `year` (YYYY) folded into one year
per currency — never converting. Savings rates reuse the 4dp monthly
convention. Per-category totals rank by spend; counts are transaction
counts, not estimates.

## Period comparison

Deltas are `period_b − period_a` per currency and per category
(label, currency). Categories flag `spike`/`drop` past
`outlier_threshold` (default 50%), or `new`/`gone` when one side is
zero; moves under `min_delta` (default 5.00) never flag. `pct` is null
when period A is 0.

## Review cadence

Counts mutating operations in the trailing 7/30 days from manifest
history. Status is getting_started / active / steady / resting, worded
kindly with no streaks and no shaming. History keeps the newest 50
operations; reads leave no trace.

## Net worth

Assets minus liabilities per currency from a workspace (non-negative
accounts as assets; overdrawn accounts plus ledger debts as
liabilities) or from plain asset/debt lists. Snapshots chain into
same-currency deltas in date order; `change_pct` is null when the
earlier point is 0. Nothing is ever converted.

## Currency and precision

One currency per request; mixed `currency` fields are a hard error.
Amounts are decimal strings — floats are rejected. Rounding mode/places
are configurable per request and always reported in `assumptions`.
