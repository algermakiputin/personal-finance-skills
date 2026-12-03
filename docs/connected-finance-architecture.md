# Connected Finance Architecture

How Personal Finance Skills talk to financial data — with Hunter Vault
MCP as one optional provider among several. Standalone and portable
modes always work without it.

## Layers

```text
skill instructions (SKILL.md + references/)
  → capability discovery (what sources exist here?)
  → provider (conversation | local file | spreadsheet | huntervault_mcp)
  → common record shape (providers.py, schema v1)
  → deterministic math (finance_core / ledger.py)
  → report + freshness + assumptions
```

- **Intelligence** (skill text) decides *what* to do. **Providers**
  supply *facts*. **Calculators** compute. No layer reaches past its
  neighbor: calculators never touch the network, and skill scripts
  never open MCP connections — the host platform owns the authorized
  connection and hands tool result text to `mcp_normalize`.

## Providers

| Provider | Source | Implemented |
|---|---|---|
| Conversation | Facts stated in chat (`mcp_conversation`) | Yes — validated, APR-missing flagged |
| LocalFile | `my-finances/` workspace (`ledger.py`) | Yes — inline + file modes |
| Spreadsheet | CSV/table snapshots (`spreadsheet_parse` / `spreadsheet_bundle`) | Yes — offline Sheets/Excel normalization |
| HunterVaultMCP | Host-invoked MCP tools 0.1.0 (`mcp_normalize`) | Yes — parse + scope + freshness helpers |

Adding a provider means: a normalizer into the common shape, a scope /
consent story, and freshness metadata. Nothing else changes.

## Capability discovery (host-aware)

1. Understand the task. 2. List candidate sources (chat facts, user
   files, connected tools). 3. Check which the host actually offers —
   an installed skill never implies an installed, connected, or
   authorized MCP server. 4. For MCP: confirm the tool exists in this
   session, confirm the granted scope covers the operation
   (`mcp_scope`), and only then call it. 5. Retrieve the minimum data
   for the task. 6. Normalize (`mcp_normalize`), surfacing `warnings`
   and `unparsed` instead of using partial data. 7. Run deterministic
   math. 8. Report with freshness notes. 9. Writes only with explicit
   user confirmation + post-write verification. 10. On any missing
   piece, fall back to portable or stateless mode — never stall, never
   invent.

Never start authentication without user consent, and never treat a
declined connection as a failure: offer manual entry or file import.

## Connected workflows (verified against tool inventory)

Read-first, using only tools that exist:

- "How much did I spend this month?" → `get_spending_summary(period)`.
- "Compare with last month" → two calls, per-currency deltas, UTC-month
  caveat stated.
- "Remaining grocery budget?" → `get_budget_progress` + user-confirmed
  currency (tool rows carry none).
- "Can I afford X?" → balances + bills + spending → `safe_to_spend`
  math, stated assumptions.
- "When debt-free? Snowball vs avalanche on my debts?" →
  `get_debt_summary` → `debt_compare` with exact APRs/minimums.
- "Monthly review / unusual spending" → spending + budget + bills +
  net worth, with truncation and staleness notes.

Writes (only with `write` scope + explicit confirmation showing the
exact entry, then verification by re-reading):

- Record expense/income → `log_expense` / `log_income`, keeping the
  echoed entry key for safe retries. There are no transfer, budget,
  debt-payment, goal, edit, or delete tools — say so and use the
  portable ledger for those.

## Live spreadsheets, host-mediated (no keys in repo)

A "live" Google Sheet or Excel workbook never connects to these
scripts directly. The host AI platform — the app the user is talking
to — owns every live fetch, and the scripts only normalize text:

1. The user shares the sheet with the host (paste CSV text, upload the
   exported file, or use the host's own Sheets/OneDrive connector).
2. The host hands plain CSV text to `spreadsheet_parse` (one export)
   or `spreadsheet_bundle` (several, e.g. monthly exports), picking
   the `google_sheets` / `excel` / `generic` mapping profile.
3. The scripts sniff delimiter and header, map columns through the
   profile's aliases, and return canonical rows plus per-row issues —
   fully offline, exactly like the MCP text parsers.

What this forbids, and why:

- No Sheets/Graph REST calls, no OAuth flows, and no API keys, tokens,
  or credentials anywhere in `packages/`, `skills/*/scripts/`, or
  fixtures. The validator's network-import ban and secrets scan
  enforce this mechanically.
- No silent refresh: every export is point-in-time. Reports record
  which export (name + exported date) the figures came from, and stale
  exports get the same explicit treatment as stale MCP syncs.
- No formula execution on either leg: emitted CSV guards risky cells
  (`'=...`), and parsing unguards them back, so a round-trip through
  Sheets can never plant a live formula.

If the host offers no live access, the same commands work on a manual
File → Download → paste flow. Either way the math downstream is
identical.

## Freshness

Connected figures reflect synced cloud data only: device-only rows are
invisible, months/days are UTC, lists truncate at 50, and no tool
reports the last sync time. Reports must include whatever sync metadata
the host supplies via `mcp_freshness` (unknown time = explicit
unknown-freshness warning) and must never claim cloud rows equal the
device state. Spreadsheet exports are point-in-time snapshots with the
same rule: name the export and its date, never imply liveness.

## Privacy and consent

Read-only by default; per-call data minimization; no credentials,
tokens, or raw tool dumps in logs, files, or eval fixtures (fictional
fixtures only). Disconnect/revoke paths are documented per platform in
`docs/installation/mcp-connect.md`. The skills stay generic and free:
Hunter Vault is the maintainer and one optional provider, never a
requirement.
