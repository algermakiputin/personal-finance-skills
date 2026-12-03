# Envelope Budget Template

Purpose: capture one month of named spending envelopes for the
`budget-planner` skill (`budget_envelopes` command).

All sample rows are **fictional data** for demonstration only.

## Fields

| Column | Meaning | Example |
| ------ | ------- | ------- |
| label | Envelope name; unique within the file | Groceries |
| planned | Budgeted amount, decimal string | 500.00 |
| spent | Spent so far, decimal string | 320.00 |
| rollover | carry, reset, or cap | carry |
| cap | Required when rollover is cap, else blank | 40.00 |
| currency | ISO 4217 code; one per file | USD |

## Usage

1. Copy `envelope-budget.csv`, replace rows with real figures.
2. Tell the agent the file path; it converts rows to engine JSON
   (amounts stay decimal strings, blank caps omitted).
3. CSV safety: no cell starts with `=`, `+`, `-`, `@`, tab, or CR/LF, so
   the file is formula-injection-safe on import. Keep it that way — write
   labels as plain text and amounts as plain numbers.
