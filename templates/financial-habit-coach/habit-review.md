# Habit Review Template

Purpose: log weekly money reviews for the `financial-habit-coach`
skill (streak tracking from history, kindly worded).

All sample rows are **fictional data** for demonstration only.

## Fields

| Column | Meaning | Example |
| ------ | ------- | ------- |
| week_ending | Week end date (YYYY-MM-DD) | 2026-10-04 |
| reviewed | yes or no | yes |
| biggest_delta | Largest move noticed, plain words | Food up 50.00 |
| next_action | Exactly one tiny action for next week | plan one grocery trip |

## Usage

1. Copy `habit-review.csv`; log one row per week after reviewing.
2. Streaks count consecutive `yes` weeks — a `no` week simply ends
   the count; the next `yes` starts a new one.
3. Tell the agent the file path; it pairs the log with
   `period_compare` deltas and `review_cadence` status.
4. CSV safety: no cell starts with `=`, `+`, `-`, `@`, tab, or CR/LF, so
   the file is formula-injection-safe on import. Keep it that way — write
   labels as plain text and amounts as plain numbers.
