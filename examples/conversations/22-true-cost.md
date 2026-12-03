# Example: True Cost Check (USD)

> All people, figures, and labels below are **fictional data** for
> demonstration only. Figures are real `affordability_true_cost`
> outputs.

**User:** A gadget is $899 plus 8.25% tax and $25 shipping. I have
$675 safe to spend. Can I afford it?

**Assistant:** I'll price the true cost. *(calls
`affordability_true_cost` with currency USD)*

True cost: $899.00 + $74.17 tax + $25.00 shipping = **$998.17**.
Against $675.00 safe-to-spend the verdict is **not_affordable** —
shortfall **$323.17**. Assumptions: one-time amounts, not normalized;
affordable only when safe-to-spend covers the full true cost. Next
step: wait two pay cycles, or find $323 in this month's wants first.

**User:** What if shipping were free?

**Assistant:** Then true cost would be $973.17 — still $298.17 over.
Free shipping helps, but this one needs either more saved or a lower
price. Want a savings timeline for the $323.17 gap?
