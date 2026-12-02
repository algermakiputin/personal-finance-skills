# Financial Review Template

Purpose: a monthly/quarterly check-in sheet. The agent fills
`this_period` from engine output; the user reviews trends and picks one
habit to improve.

All sample rows are **fictional data** for demonstration only.

## Fields

| Column | Meaning | Example |
| ------ | ------- | ------- |
| metric | cash_flow, savings_rate, dti, coverage_months, safe_to_spend, debt_total | cash_flow |
| this_period | Engine result for this period | 750.00 |
| last_period | Previous period's result | 620.00 |
| target | User's target, or empty | 800.00 |
| currency | ISO 4217 code (empty for ratios) | USD |
| note | One-line context | overtime helped |

## Usage

1. Run the review monthly; ratios (`savings_rate`, `dti`) leave currency
   empty.
2. End each review with exactly one next action — reviews change habits,
   not just numbers.
3. CSV safety: plain text/numbers only; no leading `=`, `+`, `-`, `@`.
