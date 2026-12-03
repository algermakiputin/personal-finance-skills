# Habits Walkthrough (fictional example)

Mara compares October against September to see whether the new
grocery routine stuck. All figures below are real engine outputs for
the shown inputs.

## 1. Intake

Workspace with Food expenses: $100.00 on 2026-09-05, $150.00 on
2026-10-05. Compare period_a 2026-09 with period_b 2026-10.

## 2. Engine call

```bash
echo '{"workspace": {...}, "period_a": "2026-09", ...}' \
  | python3 scripts/habits.py period_compare
```

## 3. Results

- Expenses: September $100.00 → October $150.00, delta $50.00 (+50%).
- Food flagged spike (past the 50% threshold, over the $5.00 floor).

## 4. Report (abridged)

"Mara, Food rose $50.00 in October (+50%, flagged spike) — worth one
kind look at what changed. Assumptions: deltas are period B minus A;
moves under $5.00 never flag. Next step: one tiny action — pick a
single grocery trip next week to plan ahead. Showing up to review is
the habit; the numbers are just information."
