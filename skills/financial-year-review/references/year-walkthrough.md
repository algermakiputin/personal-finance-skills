# Year Walkthrough (fictional example)

Priya closes 2026: pay $4,000.00 every month, rent $1,500.00, Food
$400.00 monthly except $900.00 in December. All figures below are
real engine outputs for the shown inputs.

## 1. Intake

Ledger workspace with the twelve months above (36 transactions).

## 2. Engine calls

```bash
echo '{"workspace": {...}, "year": "2026"}' \
  | python3 scripts/yearly.py annual_rollup
echo '{"workspace": {...}, "period_a": "2026-11", ...}' \
  | python3 scripts/yearly.py period_compare
```

## 3. Results

- 2026: income $48,000.00, expenses $23,300.00, rate 0.5146.
- By category: Rent $18,000.00, Food $5,300.00.
- November → December expenses: $1,900.00 → $2,400.00, delta
  $500.00 (+0.26); Food $400.00 → $900.00 flagged spike.

## 4. Report (abridged)

"Priya, 2026 earned $48,000.00 and kept a 0.5146 savings rate —
Rent led at $18,000.00. December ran $500.00 hotter than November
on Food (flagged spike, holiday cooking). Assumptions: annual
figures equal the twelve monthly reports; nothing converts across
currencies. Next year: one theme — keep December Food near the
$400.00 line."
