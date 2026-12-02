# Savings Goal Template

Purpose: define goals for the `savings_timeline` command
(months to goal at a fixed monthly contribution, no interest assumed).

All sample rows are **fictional data** for demonstration only.

## Fields

| Column | Meaning | Example |
| ------ | ------- | ------- |
| label | Goal nickname | laptop fund |
| goal | Target amount, decimal | 1500.00 |
| current | Saved so far, decimal | 400.00 |
| monthly_contribution | Planned monthly deposit, decimal | 150.00 |
| currency | ISO 4217 code; one per file | USD |

## Usage

1. One row per goal; the agent runs `savings_timeline` per row.
2. Months are rounded UP; a 0 contribution with an unmet goal returns
   null (never a date).
3. CSV safety: plain text/numbers only; no leading `=`, `+`, `-`, `@`.
