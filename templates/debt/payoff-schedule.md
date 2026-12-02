# Payoff Schedule Template

Purpose: record the month-by-month plan the engine returns from
`debt_simulate` so progress can be tracked offline.

All sample rows are **fictional data** for demonstration only. The
`planned_payment` column is filled from engine output, never hand-computed.

## Fields

| Column | Meaning | Example |
| ------ | ------- | ------- |
| month | 1-based month number in the plan | 3 |
| label | Debt nickname (matches inventory) | Store Card |
| planned_payment | Engine's payment for that debt/month | 355.00 |
| actual_payment | What was really paid (filled later) | 355.00 |
| remaining | Engine's remaining balance after payment | 512.20 |
| currency | ISO 4217 code; one per file | USD |
| status | planned, paid, partial, or skipped | paid |

## Usage

1. Ask the agent for a schedule; paste `planned_payment`/`remaining` from
   its output.
2. Update `actual_payment`/`status` monthly; re-run the simulation when
   reality diverges.
3. CSV safety: plain text/numbers only; no leading `=`, `+`, `-`, `@`.
