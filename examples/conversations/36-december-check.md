# Example: December Drift Check (USD)

> All people, figures, and labels below are **fictional data** for
> demonstration only. Figures are real `period_compare` outputs.

**User:** December felt expensive — was it? Compare it to November
from my ledger.

**Assistant:** I'll compare the two months. *(calls `period_compare`
for 2026-11 vs 2026-12)*

November spent **$1,900.00**, December **$2,400.00**: delta
**$500.00** (+0.26). Food drove it — **$400.00** → **$900.00**,
flagged **spike**; Rent held flat at $1,500.00. Assumptions:
deltas are December minus November; moves under $5.00 never flag.
One holiday month doesn't rewrite a 0.5146 year.

**User:** So just holiday cooking?

**Assistant:** The numbers say Food, and December timing says
holidays — the ledger can't taste the pie, so confirm it feels
right. Next step: keep January Food near the $400.00 line and
re-check.
