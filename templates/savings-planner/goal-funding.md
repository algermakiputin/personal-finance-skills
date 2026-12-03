# Goal Funding Template

Purpose: capture prioritized savings goals for the `savings-planner`
skill (`goals_allocate` command).

All sample rows are **fictional data** for demonstration only.

## Fields

| Column | Meaning | Example |
| ------ | ------- | ------- |
| label | Goal name; unique within the file | Emergency |
| target | Goal amount, decimal string | 3000.00 |
| current | Saved so far, decimal string | 2000.00 |
| priority | Lower funds first; blank funds last | 1 |
| minimum | Promised slice of the pool, decimal string | 200.00 |
| currency | ISO 4217 code; one per file | USD |

## Usage

1. Copy `goal-funding.csv`, replace rows with real figures.
2. Tell the agent the file path and the available pool; it converts
   rows to engine JSON (amounts stay decimal strings, blank priority
   and minimum omitted).
3. CSV safety: no cell starts with `=`, `+`, `-`, `@`, tab, or CR/LF, so
   the file is formula-injection-safe on import. Keep it that way — write
   labels as plain text and amounts as plain numbers.
