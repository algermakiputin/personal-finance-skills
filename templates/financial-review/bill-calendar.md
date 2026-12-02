# Bill Calendar Template

Purpose: list recurring bills with due days so the agent can flag
due-date clusters and feed committed expenses into `safe_to_spend`.

All sample rows are **fictional data** for demonstration only.

## Fields

| Column | Meaning | Example |
| ------ | ------- | ------- |
| label | Bill nickname (plain text) | rent |
| amount | Typical amount, decimal | 1100.00 |
| due_day | Day of month, 1–28 (use 28 for month-end) | 1 |
| frequency | monthly, quarterly, or annual | monthly |
| autopay | yes or no | yes |
| currency | ISO 4217 code; one per file | USD |

## Usage

1. Keep `due_day` within 1–28 so every month has the date.
2. Ask the agent for "bills due this week" or committed-expense totals.
3. CSV safety: plain text/numbers only; no leading `=`, `+`, `-`, `@`.
