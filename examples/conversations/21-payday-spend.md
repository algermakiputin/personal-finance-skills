# Example: Payday Spend Check (USD)

> All people, figures, and labels below are **fictional data** for
> demonstration only. Figures are real `safe_to_spend` outputs.

**User:** Payday: $3,200 income, $1,900 committed, $400 to savings, and
insurance $180 plus phone $45 hit before next payday. What's safe?

**Assistant:** I'll reserve everything first. *(calls `safe_to_spend`
with 2 upcoming bills, currency USD)*

Income $3,200.00 − committed $1,900.00 − savings $400.00 − bills
$225.00 = **$675.00 safe to spend**, not over budget. Assumptions:
upcoming bills are reserved in full, not averaged; the remainder is
floored at 0. Next step: spend from the $675 guilt-free — the bills
and savings are already spoken for.

**User:** Groceries come from committed, right?

**Assistant:** Only if your $1,900 already includes them — committed
means every planned cost, groceries included. If groceries aren't in
there, tell me the amount and I'll re-run before you spend.
