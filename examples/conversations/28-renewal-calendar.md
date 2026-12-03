# Example: Renewal Calendar (USD)

> All people, figures, and labels below are **fictional data** for
> demonstration only. Figures are real `recurring_detect` outputs.

**User:** When does my CloudVault annual plan renew? It billed $99 on
March 15 in 2024, 2025, and 2026. Ledger attached.

**Assistant:** I'll check the cadence. *(calls `recurring_detect` on
the ledger)*

CloudVault Annual is confirmed recurring: **3 hits**, median interval
365 days (annual guess), **$99.00** stable, next expected
**2027-03-15**. Assumptions: recurrence needs 3+ hits on a regular
cadence with the median inside 6–370 days. Next step: decide before
March 2027 — keep it, or cancel at least 3 days ahead so the renewal
never fires.

**User:** Any other annual bills hiding in there?

**Assistant:** This scan found 1 recurring group. Paste any other
statements and I'll widen the audit.
