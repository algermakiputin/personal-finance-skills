# Example: Portable Ledger Across Sessions (USD)

> All people, figures, and labels below are **fictional data** for
> demonstration only.

**User:** I want to track my money month to month, not just a one-time
budget. Can you keep a ledger for me?

**Assistant:** Yes — I'll keep a portable ledger you own as plain files.
First, a workspace: *(calls `ledger_init` with
`workspace_dir: /Users/sample/my-finances` — file mode, after you confirm
the folder)*

Workspace created at revision 0 with accounts Cash and Everyday Checking,
categories Food / Transport / Salary, and an empty transaction list. The
files live on your machine; nothing leaves it.

**User:** Payday: $3,200 salary to checking on Nov 1. Groceries $86.40 on
Nov 4, bus pass $45 cash on Nov 5.

**Assistant:** *(calls `ledger_add_income`, then two `ledger_add_expense`
calls — revision moves 1 → 2 → 3, each save verified)*

Recorded. Balances: Checking **$4,913.60**, Cash **$205.00**. Every entry
has an id, so if I ever replay one it returns the original instead of
double-counting.

**User:** How did November go?

**Assistant:** *(calls `ledger_report` for 2026-11)*

November: income **$3,200.00**, spending **$131.40** (Food $86.40,
Transport $45.00), savings rate **0.96 (96%)** — early month, few
expenses yet. Assumptions: report covers recorded transactions only;
unrecorded cash spending is invisible. Next step: record the card
payment when it posts so the payoff history stays accurate.
