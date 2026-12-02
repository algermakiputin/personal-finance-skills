# Expense Tracker Template

Purpose: log individual transactions through the month, then roll them up
by category with the `personal-finance-manager` skill.

All sample rows are **fictional data** for demonstration only.

## Fields

| Column | Meaning | Example |
| ------ | ------- | ------- |
| date | ISO date of the transaction | 2026-11-04 |
| label | What it was (plain text, no formulas) | grocery run |
| amount | Decimal number, no currency symbols | 86.40 |
| currency | ISO 4217 code; one per file | USD |
| category | needs, wants, or savings | needs |
| note | Optional context | weekly shop |

## Usage

1. Append one row per transaction; keep labels plain text.
2. Ask the agent to total by category and compare against the monthly
   budget template.
3. CSV safety: labels/notes must not start with `=`, `+`, `-`, `@`, tab,
   or CR/LF. A label like "minus tax" is fine; "-5 rebate" is not —
   rephrase to "rebate 5".
