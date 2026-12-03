# Emergency Walkthrough (fictional example)

Theo has $1,200.00 saved, spends $2,500.00 on essentials monthly,
and can set aside $300.00 a month. All figures below are real
engine outputs for the shown inputs.

## 1. Intake

Essentials $2,500.00/month, current savings $1,200.00, monthly
contribution $300.00. All USD.

## 2. Engine call

```bash
echo '{"essential_expenses": [...], ...}' \
  | python3 scripts/emergency.py emergency_tiers
```

## 3. Results

- Tiers: starter $2,500.00 (remaining $1,300.00, 5 months),
  covered $7,500.00 (remaining $6,300.00, 21 months), resilient
  $15,000.00 (remaining $13,800.00, 46 months).
- Current tier `none`, next `starter`, status `on_track`.
- Coverage today: 0.48 months.

## 4. Report (abridged)

"Theo, the starter tier needs $1,300.00 more — 5 months at your
pace. Covered and resilient follow at 21 and 46 months.
Assumptions: tiers are 1/3/6 months of essentials; no interest
growth; months rounded up. Next step: automate the $300.00 on
payday so the streak builds itself."
