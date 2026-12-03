# Year Review Template

Purpose: summarize twelve months for the `financial-year-review`
skill (annual rollup, extremes, drift check).

All sample rows are **fictional data** for demonstration only.

## Fields

| Column | Meaning | Example |
| ------ | ------- | ------- |
| month | Month (YYYY-MM) | 2026-12 |
| income | Monthly income total | 4000.00 |
| expenses | Monthly expense total | 2400.00 |
| savings_rate | (income - expenses) / income, 4dp | 0.4000 |
| biggest_category | Top spend category that month | Food |
| notes | One-line context | holiday cooking spike |

## Usage

1. Copy `year-review.csv`; log one row per month (or paste the
   engine's `annual_rollup` month rows).
2. Tell the agent the file path; it names the year's totals, the
   best/worst months, and the January-vs-December drift.
3. CSV safety: no cell starts with `=`, `+`, `-`, `@`, tab, or CR/LF, so
   the file is formula-injection-safe on import. Keep it that way — write
   labels as plain text and amounts as plain numbers.
