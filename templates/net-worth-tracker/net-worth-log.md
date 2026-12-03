# Net Worth Log Template

Purpose: keep dated snapshots for the `net-worth-tracker` skill
(per-currency totals and chained deltas).

All sample rows are **fictional data** for demonstration only.

## Fields

| Column | Meaning | Example |
| ------ | ------- | ------- |
| as_of | Snapshot date (YYYY-MM-DD) | 2026-10-31 |
| assets_total | Total assets that day | 13300.00 |
| debts_total | Total debts that day | 2300.00 |
| net_worth | Assets minus debts, same currency | 11000.00 |
| currency | ISO code for this snapshot chain | USD |
| change_since_last | Delta vs prior snapshot, plain words | up 1500.00 |

## Usage

1. Copy `net-worth-log.csv`; log one row per snapshot, same day
   each month or quarter.
2. Tell the agent the file path; it runs `net_worth` and reports
   the current total with snapshot-to-snapshot deltas.
3. One chain per currency — never convert codes into each other.
4. CSV safety: no cell starts with `=`, `+`, `-`, `@`, tab, or CR/LF, so
   the file is formula-injection-safe on import. Keep it that way — write
   labels as plain text and amounts as plain numbers.
