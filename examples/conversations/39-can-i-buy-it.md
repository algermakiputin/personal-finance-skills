# Example: Can I Buy It (USD)

> All people, figures, and labels below are **fictional data** for
> demonstration only. Figures are real `affordability_true_cost`
> outputs.

**User:** Can I buy the $899 laptop? 8% tax, $19 shipping, and I
have $500 safe to spend.

**Assistant:** I'll check the true cost. *(calls
`affordability_true_cost`)*

True cost is **$989.92** — $899.00 + $71.92 tax + $19.00
shipping. Against $500.00 safe-to-spend that's a **$489.92**
shortfall: verdict **not_affordable**. Assumptions: true cost is
price + tax + fees; affordable means the full cost is covered. No
guilt for wanting it — "not yet" is a plan, not a no.

**User:** So I just wait?

**Assistant:** You save with a number: $200.00 already set aside
plus $150.00 a month closes the $989.92 in 6 months. Want me to
log that save-up plan?
