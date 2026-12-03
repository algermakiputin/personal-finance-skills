# Methodology — Expense Analyzer

Formulas implemented by the vendored engine. All money uses Decimal with
explicit rounding (default HALF_UP, 2 places).

## Normalization

`monthly = amount × periods_per_year / 12`, with weekly=52, biweekly=26,
semi-monthly=24, monthly=12, quarterly=4, annual=1. Each entry is rounded
after conversion; the total is the sum of rounded monthlies.

## Cash flow

`cash_flow = total_income − total_expenses`, both normalized to monthly
first. Positive = surplus, negative = deficit.

## Health bundle

One call composing `savings_rate`, `debt_to_income`, and
`emergency_coverage` on a single currency, each with a plain-language
band: savings strong (20%+) / building (10–20%) / starting (3–10%) /
foundations (under 3%); DTI low (≤20%) / manageable (20–36%) / high
(>36%); coverage resilient (6+ mo) / covered (3–6 mo) / starter (1–3
mo) / building (under 1 mo). Null ratios report band `unknown`.

## Period comparison

Deltas are `period_b − period_a` per currency and per category
(label, currency). Categories flag `spike`/`drop` past
`outlier_threshold` (default 50%), or `new`/`gone` when one side is
zero; moves under `min_delta` (default 5.00) never flag. `pct` is null
when period A is 0.

## Recurring detection

Transactions group by (type, normalized description, account leg,
currency). A group is recurring with ≥ `min_occurrences` hits (default
3) on a roughly regular cadence: every gap within max(4 days, 25%) of
the median gap, median inside 6–370 days. Amount stability is reported
but never gates recurrence.

## Review cadence

Counts mutating operations in the trailing 7/30 days from manifest
history. Status is getting_started / active / steady / resting, worded
kindly with no streaks and no shaming.

## Annual rollup

Twelve `monthly_report` calls for `year` (YYYY) folded into one year
per currency — never converting. Savings rates reuse the 4dp monthly
convention.

## Net worth

Workspace mode: non-negative accounts are assets; overdrawn accounts
plus ledger debts are liabilities. Pure mode takes `{assets, debts}`
lists. Snapshots extend a per-currency delta series in date order.

## Spreadsheet parsing

Offline CSV normalization with delimiter/header sniffing, per-profile
column mapping, and formula-guard round-tripping. Unparsed cells stay
raw with row issues — never guessed.

## Currency and precision

One currency per request; mixed `currency` fields are a hard error.
Amounts are decimal strings — floats are rejected. Rounding mode/places
are configurable per request and always reported in `assumptions`.
