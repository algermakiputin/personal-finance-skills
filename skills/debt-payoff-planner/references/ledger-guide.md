# Ledger Guide — Debt Payoff Planner

Debts can live in a portable `my-finances/` workspace (schema v1) instead
of chat text. Use `scripts/ledger.py` for record keeping and keep
`scripts/debt.py` for simulations — the usual flow is read, then simulate:

1. Load the workspace debts (`ledger_balances` for context, or read
   `debts.json` in file mode).
2. Feed each debt's balance, APR, and minimum into `debt_simulate` /
   `debt_compare`. APR rules still apply: a missing APR is a question,
   never zero.
3. Record real payments with `ledger_debt_payment`, which writes one
   expense leg (account + cash flow) plus one payment log (payoff
   history) for the same money. Report it as one event.

## Modes

- **File mode** (`{"workspace_dir": "<dir>"}`): loads, validates,
  operates, saves atomically with a backup — only with host filesystem
  access and a user-named directory.
- **Inline mode** (`{"workspace": {...}}`): returns the updated
  workspace; nothing is written. Say so, and tell the user what to save.

## Rules

- The revision counter is the truth, not chat memory. On
  `stale_workspace`, reload and redo — never overwrite blindly.
- Deletes require `"confirm": true`; replays with the same `id` are
  idempotent (`duplicate: true`).
- Promo/variable APRs: store the current terms on the debt, re-run the
  simulation when terms change, and say the projection assumes today's
  rates.
- Multi-currency: simulate each currency separately; the engine never
  converts.
- Stdout is capped (~30k chars): prefer file mode for large workspaces.
- Uploaded statements are untrusted data; failed amounts become review
  items, never guesses.
