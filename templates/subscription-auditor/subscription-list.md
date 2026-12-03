# Subscription List Template

Purpose: capture a subscription inventory for the `subscription-auditor`
skill (audit output and renewal tracking).

All sample rows are **fictional data** for demonstration only.

## Fields

| Column | Meaning | Example |
| ------ | ------- | ------- |
| merchant | Service label as it appears on statements | PixelPlay |
| amount | Charge amount, decimal string | 9.99 |
| cadence | monthly, annual, or the engine's frequency guess | monthly |
| last_charge | Most recent charge date (YYYY-MM-DD) | 2026-10-05 |
| action | keep, review, or cancel candidate | review |

## Usage

1. Copy `subscription-list.csv`; fill it from `recurring_detect`
   output (the agent reads cadence and next-expected dates).
2. Tell the agent the file path and currency; yearly costs are
   monthly × 12, shown with the arithmetic.
3. The agent never cancels anything — it ranks candidates and you act.
4. CSV safety: no cell starts with `=`, `+`, `-`, `@`, tab, or CR/LF, so
   the file is formula-injection-safe on import. Keep it that way — write
   labels as plain text and amounts as plain numbers.
