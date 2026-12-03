# Spending Review Template

Purpose: capture two months of per-category spending for the
`expense-analyzer` skill (manual `period_compare` input or
`spreadsheet_parse` practice file).

All sample rows are **fictional data** for demonstration only.

## Fields

| Column | Meaning | Example |
| ------ | ------- | ------- |
| period | Month as YYYY-MM | 2026-09 |
| category | Spending category label | Food |
| amount | Decimal number, no currency symbols | 360.00 |
| currency | ISO 4217 code; one per file | USD |
| note | Optional context for the reviewer | one movie night |

## Usage

1. Copy `spending-review.csv`, replace rows with real figures.
2. Tell the agent the file path and the two periods to compare; it
   converts rows to engine JSON (amounts stay decimal strings).
3. CSV safety: no cell starts with `=`, `+`, `-`, `@`, tab, or CR/LF, so
   the file is formula-injection-safe on import. Keep it that way — write
   labels as plain text and amounts as plain numbers.
