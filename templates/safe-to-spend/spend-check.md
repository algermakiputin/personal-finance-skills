# Spend Check Template

Purpose: capture income, committed costs, savings, and upcoming bills
for the `safe-to-spend` skill (`safe_to_spend` command).

All sample rows are **fictional data** for demonstration only.

## Fields

| Column | Meaning | Example |
| ------ | ------- | ------- |
| kind | income, committed, savings, or bill | bill |
| label | Short name for the line | insurance |
| amount | Decimal number, no currency symbols | 180.00 |
| frequency | weekly, biweekly, semi-monthly, monthly, quarterly, annual | monthly |
| currency | ISO 4217 code; one per file | USD |

## Usage

1. Copy `spend-check.csv`, replace rows with real figures. Bills are
   one-time amounts reserved in full; income and committed rows are
   frequency-normalized to monthly.
2. Tell the agent the file path; it converts rows to engine JSON
   (amounts stay decimal strings).
3. CSV safety: no cell starts with `=`, `+`, `-`, `@`, tab, or CR/LF, so
   the file is formula-injection-safe on import. Keep it that way — write
   labels as plain text and amounts as plain numbers.
