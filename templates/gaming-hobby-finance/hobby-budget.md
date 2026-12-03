# Hobby Budget Template

Purpose: capture fun-money envelopes for the `gaming-hobby-finance`
skill (`budget_envelopes` command).

All sample rows are **fictional data** for demonstration only.

## Fields

| Column | Meaning | Example |
| ------ | ------- | ------- |
| envelope | Hobby envelope name | Games |
| planned | Monthly plan, decimal string | 60.00 |
| spent | Spent so far, decimal string | 25.00 |
| rollover | carry, reset, or cap | carry |

## Usage

1. Copy `hobby-budget.csv`, replace rows with real figures (one
   currency for the whole file; tell the agent which).
2. Tell the agent the file path; it converts rows to engine JSON
   (amounts stay decimal strings).
3. Play is a legitimate budget line — the agent reports neutrally
   and never lectures about hobby spending.
4. CSV safety: no cell starts with `=`, `+`, `-`, `@`, tab, or CR/LF, so
   the file is formula-injection-safe on import. Keep it that way — write
   labels as plain text and amounts as plain numbers.
