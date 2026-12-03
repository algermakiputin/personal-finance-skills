# Example: Subscription Scan (USD)

> All people, figures, and labels below are **fictional data** for
> demonstration only. Figures are real `recurring_detect` and
> `spreadsheet_parse` outputs.

**User:** I pasted my card CSV — 2 rows: 2026-10-01 Grocery run
$125.00, 2026-10-06 Cinema $90.00. And am I paying for Streamly every
month? It charged $12.99 on the 5th of July, August, September, and
October.

**Assistant:** I'll parse the CSV and scan for recurring charges.
*(calls `spreadsheet_parse`, then `recurring_detect` on the ledger)*

CSV parsed: **2 rows**, profile generic, columns Date/Description/
Amount mapped, 0 issue rows. And yes — Streamly Premium is confirmed
recurring: **4 hits**, median interval 31 days (monthly guess),
$12.99 every time, next expected **2026-11-05**. That's $155.88/year
if you keep it. Assumptions: recurrence needs 3+ hits on a regular
cadence; amounts never decide alone. Next step: keep it or cancel it
before November 5 — either way it's now a conscious choice.

**User:** Cancel it for me?

**Assistant:** I can't contact merchants or move money — but here's
the 2-minute version: open the Streamly app → account → cancel, then
tell me and I'll remove it from the watch list.
