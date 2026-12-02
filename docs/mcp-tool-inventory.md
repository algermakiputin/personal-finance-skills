# MCP Tool Inventory (hunter-vault-mcp 0.1.0)

Every tool below was read from `Huntervault/mcp-server/src/reads.ts` /
`writes.ts` on 2026-12-02. Names, schemas, and output formats are quoted
from source; the `mcp_normalize` parser pins to these exact formats.

Conventions: all reads are `readOnlyHint: true, idempotentHint: true`;
both writes are `readOnlyHint: false, idempotentHint: true` with an
optional UUID `idempotencyKey` (server mints + echoes one when omitted).
Every tool description ends with "Requires cloud sync to be on." All
amounts render `en-US` with thousands separators and 2 decimals; lists
cap at 50 rows with an `…and N more` marker.

## Reads

### get_account_summary — no required inputs

Optional: `includeArchived` (bool, default false).
Reads `cloud_accounts` (excludes archived unless asked).
Output lines: `- {name} ({type}): {CCY} {balance}`, then
`Total: {CCY} {sum} · …`. Empty: `No synced accounts found…`.

### get_net_worth — no inputs

Reads `cloud_accounts` + `cloud_debts`.
Output: `Assets (N accounts): …`, `Liabilities (N debts): …`,
`Net worth: {CCY} {sum} · …` (per-currency, never converted).

### get_spending_summary

Optional: `period` (`YYYY-MM`, default current UTC month).
Reads `cloud_expenses` + `cloud_budget_categories` (names).
Output: `Spending for {period}:` then
`- {category}: {CCY} {total} ({n} expense(s))`, then `Total: …`.
Empty: `No spending recorded for {period}.`

### get_budget_progress

Optional: `period` (`YYYY-MM`, default current UTC month).
Reads `cloud_expenses` + `cloud_budget_categories`.
Output: `Budget progress for {period}:` then either
`- {name}: {used} of {planned}[ — OVER BUDGET]` or
`- {name}: {used} spent (no budget set)`.
**No currency codes** — the parser marks currency unknown and the skill
must confirm it with the user before any math.

### get_debt_summary — no inputs

Reads `cloud_debts`.
Output lines:
`- {name}: {CCY} {balance} owed (min {minimum}, {rate}% APR)`, then
`Total owed: …`. Empty: `No synced debts found — debt-free! …`.
Feeds debt simulations directly (balance/min/APR present).

### get_goal_progress — no inputs

Reads `cloud_goals`.
Output lines: `- {name}: {CCY} {current} of {target} ({pct}%)`.

### get_upcoming_bills — no inputs

Reads `cloud_bills` where `isActive !== false`.
Output lines: `- {name}: {CCY} {amount} — paid for {YYYY-MM}` or
`- {name}: {CCY} {amount} — due in {N} day(s)` (UTC date math, month
lengths handled).

## Writes (need `write` scope)

### log_expense

Required: `account`, `category`, `amount` (> 0, account currency),
`description`. Optional: `date` (default today UTC), `notes`,
`idempotencyKey`. Resolves account by exact name (archived/system
vaults rejected with a reason) and category by exact name; upserts one
`cloud_expenses` row stamped with the account's currency.
Reply echoes the entry key: `Logged {CCY} {amount} … (entry key {uuid}
— reuse it if you retry). It appears in Hunter Vault at the next sync.`

### log_income

Required: `account`, `amount`, `name`. Optional: `category`
(income-category name), `date`, `notes`, `idempotencyKey`. Same
resolution and idempotency; upserts one `cloud_incomes` row.

## Capability matrix

| Workflow need | Status | Tool(s) | Access | Scope | Tested |
|---|---|---|---|---|---|
| Account balances | Available | get_account_summary | Read | read | Claude E2E (repo notes) |
| Net worth | Available | get_net_worth | Read | read | Claude E2E (repo notes) |
| Spending by category | Available | get_spending_summary | Read | read | Claude E2E (repo notes) |
| Budget utilization | Partial (no currency) | get_budget_progress | Read | read | Format-verified, math needs user currency |
| Debt inventory + APR | Available | get_debt_summary | Read | read | Claude E2E (repo notes) |
| Savings goals | Available | get_goal_progress | Read | read | Claude E2E (repo notes) |
| Upcoming bills | Available | get_upcoming_bills | Read | read | Claude E2E (repo notes) |
| Record expense/income | Available | log_expense, log_income | Write | write | Claude E2E (repo notes) |
| Transfers | Missing | — | — | — | Not in server; use ledger files |
| Create/update budgets | Missing | — | — | — | Not in server |
| Debt payments | Missing | — | — | — | Roadmap (`record_debt_payment`); use ledger files |
| Goal contributions | Missing | — | — | — | Not in server |
| Safe-to-spend | Missing | — | — | — | Roadmap; compute from reads |
| Period compare / 50-30-20 | Missing | — | — | — | Roadmap; compute from reads |
| Transaction history rows | Missing | — | — | — | Only aggregates exposed |
| Deletes/edits | Missing (out of scope) | — | — | — | Server intentionally omits |
| Shared Vault roles | Missing | — | — | — | Single-user scoping only |
| Sync timestamp | Missing | — | — | — | Freshness via host metadata |

No subscription or entitlement check exists in the MCP request path at
audit time; the gate is a Hunter Vault account with cloud sync on.
"Claude E2E" rows are per the Hunter Vault launch checklist (not
re-run by this project); ChatGPT verification is still pending there.
