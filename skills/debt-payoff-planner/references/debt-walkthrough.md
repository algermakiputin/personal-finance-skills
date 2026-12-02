# Debt Walkthrough (fictional example)

Jon has two cards and $200/mo extra. Currency USD.

```json
{
  "debts": [
    {"label": "Store Card", "balance": "1200.00", "apr": "0.2499",
     "minimum_payment": "35.00", "currency": "USD"},
    {"label": "Visa", "balance": "4800.00", "apr": "0.1999",
     "minimum_payment": "120.00", "currency": "USD"}
  ],
  "extra_payment": "200.00",
  "currency": "USD"
}
```

## 1. Compare

```bash
echo '<request>' | python3 scripts/debt.py debt_compare
```

Snowball targets Store Card first ($355/mo); avalanche targets it too
here (highest APR and smallest balance coincide) — note the tie plainly
instead of forcing a contrast. Either way the budget is $355/mo.

## 2. Simulate the chosen strategy

```bash
echo '{"debts": [...], "strategy": "snowball", "extra_payment": "200.00"}' \
  | python3 scripts/debt.py debt_simulate
```

## 3. Report (abridged)

"Jon, at $355/mo both strategies clear both cards in 21 months with
$1,127.48 in total interest (engine figures + assumptions) — a tie.
Store Card clears around month 4; its $35 minimum then rolls into Visa.
Assumptions: monthly interest = balance × APR / 12; budget held
constant; final month pays only what's owed. Next step: automate the
$200 extra on payday so the waterfall never stalls."
