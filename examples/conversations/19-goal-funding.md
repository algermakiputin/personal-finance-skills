# Example: Goal Funding (USD)

> All people, figures, and labels below are **fictional data** for
> demonstration only. Figures are real `goals_allocate` outputs.

**User:** I have $1,000 to split: Emergency fund ($3,000 target,
$2,000 saved, top priority, $200 minimum), Trip ($1,500 target, $500
saved, second priority, $100 minimum), and a Bike ($600, nothing
saved, no priority).

**Assistant:** I'll allocate the pool. *(calls `goals_allocate` with
currency USD)*

Emergency gets **$900.00** (funded-after $2,900.00 — nearly done).
Trip gets its **$100.00** minimum (funded-after $600.00). Bike gets
**$0.00** — the pool is exhausted and it has no priority. Total need
$2,600.00, allocated $1,000.00, status partial. Assumptions: minimums
fund first in priority order, then remaining need. Next step: automate
$200/month to Emergency so it closes on its own.

**User:** What if I add $200 more?

**Assistant:** Then Emergency closes fully ($100 more finishes it) and
the remaining $100 flows to Trip ($700 funded-after) — Bike still
waits. Want me to re-run with $1,200 to confirm?
