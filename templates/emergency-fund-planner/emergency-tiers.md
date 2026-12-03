# Emergency Tiers Template

Purpose: track buffer rungs for the `emergency-fund-planner`
skill (1/3/6-month targets from essentials).

All sample rows are **fictional data** for demonstration only.

## Fields

| Column | Meaning | Example |
| ------ | ------- | ------- |
| tier | starter, covered, or resilient | starter |
| months | Months of essentials this tier holds | 1 |
| target | Tier target amount | 2500.00 |
| remaining | Amount left to fill the tier | 1300.00 |
| months_to_fill | Months at the current pace, rounded up | 5 |
| status | next, planned, or funded | next |

## Usage

1. Copy `emergency-tiers.csv`; update `remaining` as the buffer
   grows (or paste the engine's `emergency_tiers` rows).
2. Tell the agent the file path plus the monthly contribution;
   it reports the current tier and the fill timeline.
3. CSV safety: no cell starts with `=`, `+`, `-`, `@`, tab, or CR/LF, so
   the file is formula-injection-safe on import. Keep it that way — write
   labels as plain text and amounts as plain numbers.
