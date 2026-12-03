# Example: Subscription Purge (USD)

> All people, figures, and labels below are **fictional data** for
> demonstration only. Figures are real `recurring_detect` outputs.

**User:** Am I still paying for PixelPlay? It charged $9.99 on the 5th
of July, August, September, and October. My ledger is attached.

**Assistant:** I'll scan for recurring charges. *(calls
`recurring_detect` on the ledger)*

Yes — PixelPlay Monthly is confirmed recurring: **4 hits**, median
interval 31 days (monthly guess), **$9.99** stable every time, next
expected **2026-11-05**. That's $119.88/year (9.99 × 12) if you keep
it. Assumptions: recurrence needs 3+ hits on a regular cadence;
amounts never decide alone. Next step: keep it deliberately or cancel
before November 5.

**User:** Cancel it for me?

**Assistant:** I can't contact merchants or move money — but here's
the 2-minute version: open the PixelPlay app → account → cancel, then
tell me and I'll confirm it's gone in next month's audit.
