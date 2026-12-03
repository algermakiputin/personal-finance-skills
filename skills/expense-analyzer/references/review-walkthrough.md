# Review Walkthrough (fictional example)

Tomas compares October against September in his portable ledger. All
figures below are real engine outputs for the shown inputs.

## 1. Intake

Workspace with Food and Fun categories, September and October
expenses recorded. Currency USD.

## 2. Engine call

```bash
echo '{"workspace": {...}, "period_a": "2026-09", "period_b": "2026-10"}' \
  | python3 scripts/analyzer.py period_compare
```

## 3. Results

- Expenses: $400.00 → $590.00, delta $190.00, pct 0.48.
- Food: $360.00 → $380.00, delta $20.00, no flag.
- Fun: $40.00 → $210.00, delta $170.00, pct 4.25, flag **spike**.

## 4. Report (abridged)

"Tomas, October ran $190 over September, driven by Fun ($40 to $210 —
a spike, mostly the concert). Food is steady at +$20. Assumptions:
deltas are October minus September; moves under $5 never flag. Next
step: give Fun its own monthly cap so concerts stop surprising you."
