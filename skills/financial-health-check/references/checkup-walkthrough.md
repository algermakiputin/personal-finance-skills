# Checkup Walkthrough (fictional example)

Noor runs a first money checkup: one ratio bundle plus plain-language
bands. All figures below are real engine outputs for the shown inputs.

## 1. Intake

Monthly pay $5,000.00, saving $800.00, card payments $300.00,
emergency savings $6,000.00, essentials $2,500.00. Currency USD.

## 2. Engine call

```bash
echo '{"income": [...], "savings": "800.00", ...}' \
  | python3 scripts/health.py health_bundle
```

## 3. Results

- Savings rate 0.16 → band building (10–20%).
- DTI 0.06 → band low (20% or less).
- Coverage 2.40 months → band starter (1–3 mo).

## 4. Report (abridged)

"Noor, a solid start: saving is building at 16%, debt load is low at
6%, and the emergency buffer covers 2.4 months (starter band).
Bands are rough guidance, not a verdict. Assumptions: one consistent
currency, null ratios report unknown. Next step: push the buffer
toward 3 months to reach covered."
