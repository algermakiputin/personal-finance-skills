# Emergency Fund Template

Purpose: size an emergency fund with the `emergency_coverage` command
(coverage = savings / monthly essentials; guidance 3–6 months).

All sample rows are **fictional data** for demonstration only.

## Fields

| Column | Meaning | Example |
| ------ | ------- | ------- |
| section | `savings` (one row) or `essential` (monthly must-pay) | essential |
| label | Savings account nickname or essential name | rent share |
| amount | Decimal, no symbols | 1100.00 |
| frequency | monthly, quarterly, or annual | monthly |
| currency | ISO 4217 code; one per file | USD |

## Usage

1. Exactly one `savings` row; one `essential` row per must-pay bill.
2. The agent normalizes essentials to monthly and divides into savings.
3. CSV safety: plain text/numbers only; no leading `=`, `+`, `-`, `@`.
