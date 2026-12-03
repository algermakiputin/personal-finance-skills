# Envelope Walkthrough (fictional example)

Priya plans September with three envelopes: Groceries (carry), Dining
(reset), and Transport (capped carry). All figures below are real
engine outputs for the shown inputs.

## 1. Intake

Envelopes: Groceries planned $500.00, spent $320.00, rollover carry;
Dining planned $200.00, spent $215.00; Transport planned $180.00,
spent $150.00, rollover cap $40.00. Currency USD.

## 2. Engine call

```bash
echo '{"envelopes": [...], "currency": "USD"}' \
  | python3 scripts/planner.py budget_envelopes
```

## 3. Results

- Groceries: remaining $180.00, rollover $180.00, next planned $680.00.
- Dining: remaining -$15.00, status overspent, rollover $0.00.
- Transport: remaining $30.00, rollover $30.00 (under the $40 cap),
  next planned $210.00.
- Totals: planned $880.00, spent $685.00, remaining $195.00;
  status overspent (Dining).

## 4. Report (abridged)

"Priya, Groceries rolls $180 forward to $680 next month, but Dining is
$15 over — move $15 from Groceries or trim one dinner out. Assumptions:
remaining = planned − spent; overspent envelopes carry nothing forward.
Next step: set Dining to capped carry so small savings survive."
