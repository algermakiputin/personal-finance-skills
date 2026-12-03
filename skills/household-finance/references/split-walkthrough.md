# Split Walkthrough (fictional example)

Ana and Ben share a flat: rent splits proportionally to income,
internet splits equally. All figures below are real engine outputs
for the shown inputs.

## 1. Intake

Members: Ana (income $4,000.00), Ben (income $2,000.00). Expenses:
Rent $1,500.00 proportional; Internet $60.00 equal. Currency USD.

## 2. Engine call

```bash
echo '{"members": [...], "expenses": [...], "currency": "USD"}' \
  | python3 scripts/household.py household_split
```

## 3. Results

- Rent: Ana owes $1,000.00, Ben owes $500.00.
- Internet: Ana owes $30.00, Ben owes $30.00.
- Totals: Ana $1,030.00, Ben $530.00.

## 4. Report (abridged)

"Ana, you owe $1,030.00 and Ben owes $530.00. Rent follows your
incomes ($1,000 vs $500) while internet is $30 each. Assumptions:
proportional splits use monthly-equivalent incomes, and the last
member absorbs rounding so shares always sum to the total. Next step:
set a monthly settle-up date so neither of you has to chase."
