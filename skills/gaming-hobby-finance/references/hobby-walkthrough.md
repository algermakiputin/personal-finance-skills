# Hobby Walkthrough (fictional example)

Rin wants a $59.99 game and checks the true cost against fun money
first. All figures below are real engine outputs for the shown inputs.

## 1. Intake

Price $59.99, tax rate 0.08, shipping fee $4.99, fun money
(safe-to-spend) $120.00. Currency USD.

## 2. Engine call

```bash
echo '{"price": "59.99", "tax_rate": "0.08", ...}' \
  | python3 scripts/hobby.py affordability_true_cost
```

## 3. Results

- Tax $4.80, fees $4.99, true cost $69.78.
- Verdict affordable (shortfall $0.00); $120.00 covers it.

## 4. Report (abridged)

"Rin, the game truly costs $69.78 ($59.99 + $4.80 tax + $4.99
shipping) and your $120.00 of fun money covers it — verdict:
affordable. Assumptions: true cost is price + tax + fees; affordable
when safe-to-spend covers it fully. Next step: give the leftover a
job — roll it into a hobby envelope for the next release."
