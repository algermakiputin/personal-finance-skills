# Debt Inventory Template

Purpose: list every debt once so the `debt-payoff-planner` skill can run
`debt_compare` / `debt_simulate`.

All sample rows are **fictional data** for demonstration only.

## Fields

| Column | Meaning | Example |
| ------ | ------- | ------- |
| label | Unique nickname (never real account numbers) | Store Card |
| balance | Amount owed, decimal, no symbols | 1200.00 |
| apr | Annual rate as FRACTION (19.99% → 0.1999) | 0.2499 |
| minimum_payment | Required monthly minimum, decimal | 35.00 |
| promo_apr | Promo rate fraction, or empty | 0.0000 |
| promo_months | Months the promo lasts, or empty | 6 |
| currency | ISO 4217 code; one per file | USD |

## Usage

1. One row per debt; keep labels unique.
2. Never leave `apr` blank — a missing APR is an error, never 0. Ask the
   lender or statement for the rate.
3. CSV safety: plain text/numbers only; no cell may start with `=`, `+`,
   `-`, `@`, tab, or CR/LF.
