# Member Split Template

Purpose: capture household members and shared expenses for the
`household-finance` skill (`household_split` command).

All sample rows are **fictional data** for demonstration only.

## Fields

| Column | Meaning | Example |
| ------ | ------- | ------- |
| member_name | Member label; unique within the file | Ana |
| member_income | Monthly-equivalent income, decimal string (needed for proportional) | 4000.00 |
| expense_label | Shared bill name | Rent |
| expense_amount | Bill total, decimal string | 1500.00 |
| method | equal, proportional, shares, or custom | proportional |

## Usage

1. Copy `member-split.csv`, replace rows with real figures (one row
   per member per expense; repeat the expense for each member).
2. Tell the agent the file path and currency; it converts rows to
   engine JSON (amounts stay decimal strings).
3. For `shares`, add a weight column in chat; for `custom`, give the
   exact per-member amounts (they must sum to the expense).
4. CSV safety: no cell starts with `=`, `+`, `-`, `@`, tab, or CR/LF, so
   the file is formula-injection-safe on import. Keep it that way — write
   labels as plain text and amounts as plain numbers.
