# Reset Walkthrough (fictional example)

Jonah's bills piled up after a move and he wants one calm month-one
plan. All figures below are real engine outputs for the shown inputs.

## 1. Intake

Pay $3,200.00; essentials rent $1,400.00, groceries $450.00,
utilities $180.00, transport $120.00; minimums Card A $85.00, Card
B $60.00; buffer target $200.00, savings target $100.00. All USD.

## 2. Engine call

```bash
echo '{"income": [...], "essentials": [...], ...}' \
  | python3 scripts/reset.py reset_plan
```

## 3. Results

- Committed: essentials $2,150.00 + minimums $145.00 = $2,295.00.
- Buffer $200.00 and savings $100.00 fully funded; extra $605.00.
- Status `stable`.
- If pay were $2,000.00 instead, the same bills give a $235.00
  shortfall with savings paused — status `shortfall`.

## 4. Report (abridged)

"Jonah, the month covers: $2,295.00 committed, buffer and savings
funded, $605.00 extra left — status stable. Assumptions: minimums
first (essentials, debt minimums, buffer, savings, then extra); a
shortfall would pause savings and extras, never invent income.
Next step: set the two minimums to autopay so the reset sticks."
