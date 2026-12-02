# Monthly Budget Template

Purpose: capture one month of take-home income and planned spending for
the `personal-finance-manager` skill (`normalize`, `cash_flow`,
`budget_allocation` commands).

All sample rows are **fictional data** for demonstration only.

## Fields

| Column | Meaning | Example |
| ------ | ------- | ------- |
| section | `income` or `expense` | expense |
| label | Short name; maps to an expense category | rent |
| amount | Decimal number, no currency symbols | 1100.00 |
| frequency | weekly, biweekly, semi-monthly, monthly, quarterly, annual | monthly |
| currency | ISO 4217 code; one per file | USD |
| category | needs, wants, or savings | needs |

## Usage

1. Copy `monthly-budget.csv`, replace rows with real figures.
2. Tell the agent the file path and currency; it converts rows to engine
   JSON (amounts stay decimal strings).
3. CSV safety: no cell starts with `=`, `+`, `-`, `@`, tab, or CR/LF, so
   the file is formula-injection-safe on import. Keep it that way — write
   labels as plain text and amounts as plain numbers.
