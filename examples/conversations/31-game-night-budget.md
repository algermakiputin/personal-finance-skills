# Example: Game Night Budget (USD)

> All people, figures, and labels below are **fictional data** for
> demonstration only. Figures are real `affordability_true_cost`
> outputs.

**User:** Can I grab the $59.99 game tonight? Tax is 8%, shipping
$4.99, and I have $120 of fun money left.

**Assistant:** I'll true-cost it. *(calls `affordability_true_cost`
with currency USD)*

True cost **$69.78** ($59.99 + $4.80 tax + $4.99 shipping) against
$120.00 of fun money — verdict: **affordable** (shortfall $0.00).
Assumptions: affordable when safe-to-spend covers the full true cost.
Next step: roll the leftover into your Games envelope for the next
release.

**User:** Sweet — what about the $30 expansion too?

**Assistant:** That needs a fresh check with the new price and the
remaining fun money — give me the numbers and I'll re-run it.
