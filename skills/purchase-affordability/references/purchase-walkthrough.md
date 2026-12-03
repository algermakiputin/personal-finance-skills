# Purchase Walkthrough (fictional example)

Amara eyes a $899.00 laptop (8% tax, $19.00 shipping) with $500.00
safe to spend, $200.00 already saved, and $150.00 a month to set
aside. All figures below are real engine outputs for the shown inputs.

## 1. Intake

Price $899.00, tax rate 0.08, shipping $19.00, safe-to-spend
$500.00. Save-up: current $200.00, $150.00/month. All USD.

## 2. Engine calls

```bash
echo '{"price": "899.00", ...}' \
  | python3 scripts/purchase.py affordability_true_cost
echo '{"goal": "989.92", ...}' \
  | python3 scripts/purchase.py savings_timeline
```

## 3. Results

- True cost $989.92 (tax $71.92 + shipping $19.00); shortfall
  $489.92; verdict `not_affordable`.
- Save-up: 6 months at $150.00/month from $200.00 saved.

## 4. Report (abridged)

"Amara, the laptop's true cost is $989.92 — $489.92 past your
$500.00 safe-to-spend, so the verdict is not affordable today.
Assumptions: true cost is price + tax + fees; affordable means the
full cost is covered. Next step: the save-up takes 6 months at
$150.00 — or check refurbished stock to cut the goal."
