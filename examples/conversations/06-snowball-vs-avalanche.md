# Example: Snowball vs Avalanche (USD)

> All people, figures, and labels below are **fictional data** for
> demonstration only.

**User:** Card A $900 @ 19.99% min $30; Card B $5,200 @ 26.99% min $130.
Extra $180. Snowball or avalanche?

**Assistant:** *(calls `debt_compare`, currency USD)*

- Snowball (A first): 24 months, $1,775.46 interest. First payoff month 5.
- Avalanche (B first): 23 months, $1,672.17 interest.
- Lower-interest winner: **avalanche**, saving ~$103 and ~1 month.

The gap is small (~6%), so either is defensible: pick snowball if you
want the month-5 win, avalanche to minimize cost. Both assume a $340/mo
budget held constant. Never minimums-only — that road is years longer.

**User:** Snowball then. When is Card A gone?

**Assistant:** *(calls `debt_simulate` snowball)* Card A clears in
**month 5**; its $30 minimum joins the attack on Card B from month 6.
Debt-free date ≈ 24 months from your start month.
