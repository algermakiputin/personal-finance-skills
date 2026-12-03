# Methodology — Financial Habit Coach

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

## Streaks from history (no schema changes)

Streaks are derived, never stored: consecutive active weeks are read
off manifest history counts (`operations_last_7d/30d`,
`days_since_activity`) and narrated in the reply. No field, score, or
table is added to the workspace — the ledger schema is untouched, and
a pause reads as resting, never as a broken score.

## Annual rollup

Twelve `monthly_report` calls for `year` (YYYY) folded into one year
per currency — never converting. Savings rates reuse the 4dp monthly
convention.

## Currency and precision

One currency per request; mixed `currency` fields are a hard error.
Amounts are decimal strings — floats are rejected. Rounding mode/places
are configurable per request and always reported in `assumptions`.
