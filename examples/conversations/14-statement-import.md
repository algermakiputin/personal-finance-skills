# Example: Bank Statement Import With Review (EUR)

> All people, figures, and labels below are **fictional data** for
> demonstration only.

**User:** I exported last month as CSV from my bank. Can you import it?
(pastes CSV with `Posted,Details,Out,In` columns)

**Assistant:** I'll stage it for review first — nothing lands in your
ledger until you approve it. *(calls `ledger_import` with a
date/description/debit/credit mapping, MDY dates, currency EUR, default
account Everyday Checking)*

Staged 24 rows: **19 ready**, **4 need review**, **1 duplicate**. The
duplicate matches an existing Nov 3 grocery run (€42.10, same account
and description). Needs-review items: two rows with an unknown account
name, one row where debit and credit are both set, one blank
description. Want to fix those four, or skip them?

**User:** Skip the blank one, put the unknown-account ones on Cash, take
the debit side for the both-set row, and skip the duplicate.

**Assistant:** *(calls `ledger_commit` with overrides for the three
account/leg fixes, `force_reviewed: true` for those items only; the
blank and duplicate rows stay queued)*

Committed **22 transactions**; 2 skipped and still queued (1 blank, 1
duplicate). Balances updated: Checking **€2,140.55**, Cash **€310.20**.
Assumptions: debit column = spending, credit column = income; dates read
month-first. Next step: run `ledger_reconcile` against your closing
statement to confirm everything landed.
