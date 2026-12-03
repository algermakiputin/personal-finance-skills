# Example: Envelope Budget (USD)

> All people, figures, and labels below are **fictional data** for
> demonstration only. Figures are real `budget_envelopes` outputs.

**User:** I want September envelopes: $500 Groceries with carryover,
$200 Dining that resets, $180 Transport with capped carryover at $40.
So far I spent $320, $215, and $150.

**Assistant:** I'll run your envelopes. *(calls `budget_envelopes`
with currency USD)*

Groceries has **$180.00** left and rolls it all forward — $680.00
planned next month. Transport keeps **$30.00** (under your $40 cap),
so $210.00 next month. Dining is **$15.00 overspent** ($200 planned,
$215 spent) and carries nothing forward. Totals: $880.00 planned,
$685.00 spent, $195.00 remaining; overall status overspent because of
Dining. Assumptions: remaining = planned − spent; overspent envelopes
carry nothing forward. Next step: move $15 from Groceries to cover
Dining, or trim one dinner out.

**User:** What if I switch Dining to capped carry at $25?

**Assistant:** The cap only affects *unused* money, and Dining has
none — it stays overspent at -$15.00 either way. Caps help months you
underspend; this month needs a reallocation instead.
