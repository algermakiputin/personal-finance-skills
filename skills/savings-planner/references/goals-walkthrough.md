# Goals Walkthrough (fictional example)

Ana splits $1,000 of savings across three goals. All figures below
are real engine outputs for the shown inputs.

## 1. Intake

Available $1,000.00. Goals: Emergency target $3,000.00, current
$2,000.00, priority 1, minimum $200.00; Trip target $1,500.00,
current $500.00, priority 2, minimum $100.00; Bike target $600.00,
current $0.00. Currency USD.

## 2. Engine call

```bash
echo '{"available": "1000.00", "goals": [...], "currency": "USD"}' \
  | python3 scripts/savings.py goals_allocate
```

## 3. Results

- Emergency: allocated $900.00, funded-after $2,900.00.
- Trip: allocated $100.00 (minimum only), funded-after $600.00.
- Bike: allocated $0.00 — lower priority, pool exhausted.
- Total need $2,600.00, allocated $1,000.00, status partial.

## 4. Report (abridged)

"Ana, your $1,000 nearly finishes the emergency fund ($2,900 of
$3,000) and keeps Trip alive at its $100 minimum. Bike waits for next
month. Assumptions: minimums fund first in priority order, then
remaining need. Next step: automate $200 to Emergency so it closes
without thinking about it."
