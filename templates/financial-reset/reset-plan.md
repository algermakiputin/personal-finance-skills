# Reset Plan Template

Purpose: triage one month for the `financial-reset` skill
(minimums-first order, stable/tight/shortfall verdict).

All sample rows are **fictional data** for demonstration only.

## Fields

| Column | Meaning | Example |
| ------ | ------- | ------- |
| bucket | income, essential, minimum, or target | essential |
| label | Bill, debt, or goal name | rent |
| amount | Monthly amount, decimal string | 1400.00 |
| frequency | Pay cadence (income rows) | monthly |
| notes | Priority or handling note | top priority |

## Usage

1. Copy `reset-plan.csv`; fill one row per income source, essential
   bill, debt minimum, and target.
2. Order is fixed: essentials, then every minimum, then buffer,
   then savings. On a shortfall, pause targets first.
3. Tell the agent the file path; it runs `reset_plan` and reports
   the status word with the exact extra or shortfall.
4. CSV safety: no cell starts with `=`, `+`, `-`, `@`, tab, or CR/LF, so
   the file is formula-injection-safe on import. Keep it that way — write
   labels as plain text and amounts as plain numbers.
