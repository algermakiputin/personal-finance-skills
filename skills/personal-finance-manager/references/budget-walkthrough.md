# Budget Walkthrough (fictional example)

Maya, a salaried designer, earns $3,200/month take-home and wants a
50/30/20 budget plus her cash flow.

## 1. Intake

Income: `[{"label": "salary", "amount": "3200.00", "frequency": "monthly"}]`.
Expenses: rent $1,100, groceries $420, transport $180, utilities $140,
subscriptions $45, dining $220, misc $345 (all monthly). Currency USD.

## 2. Engine calls

```bash
echo '{"income": [...], "expenses": [...], "currency": "USD"}' \
  | python3 scripts/budget.py cash_flow
echo '{"take_home_pay": "3200.00", "method": "fifty_thirty_twenty", "currency": "USD"}' \
  | python3 scripts/budget.py budget_allocation
```

## 3. Results

- cash_flow: income $3,200.00 − expenses $2,450.00 = **$750.00**.
- 50/30/20: needs $1,600.00, wants $960.00, savings $640.00.

## 4. Report (abridged)

"Maya, your cash flow is +$750/mo. A 50/30/20 split gives $640/mo to
savings — your current $400/mo leaves $240/mo of headroom. Assumptions:
figures normalized to monthly; savings absorbs rounding. Next step:
automate a $640 transfer on payday (pay-yourself-first)."
