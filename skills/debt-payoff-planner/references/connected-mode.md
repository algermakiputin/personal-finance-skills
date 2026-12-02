# Connected Mode — Debt Payoff Planner (optional)

Hunter Vault can act as an **optional** data provider through its MCP
server. Everything in this skill works without it; use this page only
when the user connects (or asks to connect) their account.

## Ground rules

- The host owns the MCP connection; skill scripts only normalize tool
  result text (`mcp_normalize`). Never connect or authenticate from a
  script, and never start sign-in without explicit consent.
- Check per session that the tool is listed and the scope granted
  (`mcp_scope`). If the user declines, use manual entry or the ledger.

## Debt-relevant tools (server 0.1.0)

- `get_debt_summary` → balances, minimums, APRs: feed these straight
  into `debt_simulate` / `debt_compare`. A debt with no stated APR is
  still a question, never zero.
- `get_account_summary` → which account a payment comes from.
- `get_spending_summary` / `get_budget_progress` → how much extra the
  user can actually pay (budget rows carry **no currency** — confirm it
  first).
- `log_expense` / `log_income` (need `write` scope) → record payments
  as categorized expenses. There is **no** debt-payment tool: log the
  payment as an expense, keep the echoed entry key, and mirror it in
  the portable ledger's payment log if the user keeps one.

## Workflow

1. Confirm connection + scope. 2. Pull debts (and budget room for the
   extra payment). 3. Normalize (`mcp_normalize`); surface warnings and
   unparsed lines. 4. Simulate through `debt.py`. 5. Report payoff
   order, months, interest, debt-free date, plus freshness notes
   (synced data only, UTC, unknown sync time stated). 6. Payment
   logging only with scope + explicit confirmation of the exact entry +
   post-write re-read.

If tools are missing, expired, or unreachable, say which and fall back
to manual or ledger mode; see `docs/installation/mcp-connect.md`.
