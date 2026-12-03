# Spend Walkthrough (fictional example)

Leo earns $3,200/month and wonders whether an $899 gadget fits. All
figures below are real engine outputs for the shown inputs.

## 1. Intake

Income $3,200.00, committed $1,900.00, savings target $400.00,
upcoming bills: insurance $180.00, phone $45.00. Purchase: price
$899.00, tax rate 0.0825, $25.00 shipping. Currency USD.

## 2. Engine calls

```bash
echo '{"income": [...], "committed_expenses": [...],
  "savings_target": "400.00", "upcoming_bills": [...]}' \
  | python3 scripts/spend.py safe_to_spend
echo '{"price": "899.00", "tax_rate": "0.0825",
  "fees": [...], "safe_to_spend": "675.00"}' \
  | python3 scripts/spend.py affordability_true_cost
```

## 3. Results

- Safe-to-spend: $675.00 (bills reserved: $225.00).
- True cost: $998.17 (price $899.00 + tax $74.17 + fees $25.00).
- Verdict not_affordable; shortfall $323.17.

## 4. Report (abridged)

"Leo, you have $675 safe to spend after bills and savings, but the
gadget truly costs $998.17 — $323.17 over. Assumptions: bills reserved
in full; tax at 8.25%. Next step: wait two pay cycles or find $323 in
this month's wants before buying."
