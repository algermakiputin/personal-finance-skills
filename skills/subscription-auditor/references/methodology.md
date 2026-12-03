# Methodology — Subscription Auditor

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

## Recurring detection

Transactions group by (type, normalized description, account leg,
currency). A group is recurring with ≥ `min_occurrences` hits (default
3) on a roughly regular cadence: every gap within max(4 days, 25%) of
the median gap, median inside 6–370 days. Amount stability is reported
but never gates recurrence. Each candidate reports a
`frequency_guess` and `next_expected` date.

## Period comparison

Deltas are `period_b − period_a` per currency and per category
(label, currency). Categories flag `spike`/`drop` past
`outlier_threshold` (default 50%), or `new`/`gone` when one side is
zero; moves under `min_delta` (default 5.00) never flag. `pct` is null
when period A is 0.

## Spreadsheet parsing

One CSV export is normalized offline into a table: delimiter sniffed,
columns mapped (date/description/amount), rows validated with amounts
as decimal strings. Unparseable rows surface as issues — never silent
guesses. Use it to feed pasted statements into `recurring_detect`.

## Currency and precision

One currency per request; mixed `currency` fields are a hard error.
Amounts are decimal strings — floats are rejected. Rounding mode/places
are configurable per request and always reported in `assumptions`.
