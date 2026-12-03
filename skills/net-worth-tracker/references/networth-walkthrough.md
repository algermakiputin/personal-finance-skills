# Net Worth Walkthrough (fictional example)

Sam logs checking $4,200.00 and savings $9,100.00 against Card A
$2,300.00, with July and October snapshots. All figures below are
real engine outputs for the shown inputs.

## 1. Intake

Assets checking $4,200.00 + savings $9,100.00; debts Card A
$2,300.00; snapshots 2026-07-31 (net $9,500.00) and 2026-10-31
(net $11,000.00). All USD.

## 2. Engine call

```bash
echo '{"assets": [...], "snapshots": [...], ...}' \
  | python3 scripts/networth.py net_worth
```

## 3. Results

- Net worth $11,000.00 (assets $13,300.00, debts $2,300.00).
- July → October delta $1,500.00 (+0.16).
- A EUR account beside USD balances reports per code (MULTI):
  USD 1900.00 and EUR 1000.00 stay separate, never converted.

## 4. Report (abridged)

"Sam, net worth is $11,000.00 — up $1,500.00 (+0.16) since July
on steady saving and a smaller card balance. Assumptions: per
currency, never converted; deltas chain same-currency snapshots
in date order. Next step: log the January snapshot to keep the
quarterly chain unbroken."
