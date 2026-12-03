# Audit Walkthrough (fictional example)

Theo suspects a forgotten streaming charge. The ledger holds four
PixelPlay hits plus one grocery shop. All figures below are real
engine outputs for the shown inputs.

## 1. Intake

Workspace with account a1 (USD): PixelPlay Monthly $9.99 on
2026-07-05, 2026-08-05, 2026-09-05, 2026-10-05; Corner Groceries
$64.20 once on 2026-10-02.

## 2. Engine call

```bash
echo '{"workspace": {...}}' \
  | python3 scripts/subscriptions.py recurring_detect
```

## 3. Results

- PixelPlay Monthly: 4 hits, median interval 31 days, frequency
  guess monthly, amount $9.99 stable, recurring true, next expected
  2026-11-05.
- 1 group seen, 1 recurring (the single grocery shop is not a group).

## 4. Report (abridged)

"Theo, confirmed: PixelPlay Monthly at $9.99, every ~31 days, next
expected November 5 — that is $119.88 a year (9.99 × 12) if you keep
it. Assumptions: recurrence needs 3+ hits on a regular cadence;
amounts never decide alone. Next step: keep it deliberately or cancel
before November 5."
