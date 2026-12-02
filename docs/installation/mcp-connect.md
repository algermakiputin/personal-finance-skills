# Connecting Hunter Vault (optional, connected mode)

Personal Finance Skills work fully without any account. This page covers
the **optional** connection to Hunter Vault's MCP server so the skills
can read your synced budgets, debts, goals, and bills (and, with your
approval, log income/expenses). Skills and connection are separate
steps: installing a skill never connects anything.

- MCP endpoint: `https://mcp.huntervault.app/mcp` (Streamable HTTP).
  The `/health` URL only checks liveness — it is not the connection.
- Requirements: a Hunter Vault account with **cloud sync on**
  (device-only data is never visible to the server), plus a host that
  supports remote MCP servers with OAuth login.
- Status notes below marked (repo notes) come from Hunter Vault's own
  launch checklist, rechecked 2026-12-02, not re-run by this project.

## Claude (custom connector) — verified path (repo notes)

1. In Claude, add a custom connector with server URL
   `https://mcp.huntervault.app/mcp`.
2. Sign in when prompted (Google or email; Apple unavailable at audit
   time) and approve the consent screen. Default scopes are
   `read write`; you can reconnect with `read` only for a read-only
   setup — write tools will then refuse cleanly.
3. Test read-only: ask "What are my account balances?" The skill should
   answer from `get_account_summary` with a freshness note.
4. Test a write (optional): ask to log a small test expense, confirm
   the exact entry, then check it appears in the app after sync.

## ChatGPT (developer mode) — UNVERIFIED here

Same server URL and OAuth flow are expected to work in developer mode
(Plus/Pro with developer mode on, per repo notes), but this path had
not been verified at audit time. Do not treat ChatGPT connection steps
as confirmed until a verified run is recorded in
`docs/mcp-security-review.md`.

## Other MCP clients

Any client supporting Streamable HTTP + OAuth 2.0 (DCR + PKCE) should
work with the `/mcp` URL and discovery at
`/.well-known/oauth-authorization-server`. No per-client one-click
setup is claimed — follow your client's "add remote MCP server" flow.

## Disconnecting and revoking

- Disconnect in the host (remove/disable the connector) to stop all
  access immediately; the skills keep working in portable/stateless
  mode with no changes needed.
- To revoke tokens server-side as well, sign out of the Hunter Vault
  connection where the host manages it (re-auth is required to
  reconnect). Refresh tokens rotate and expire (30 days); access
  tokens last 1 hour.
- After disconnecting, pasted chat history may still show figures from
  the session — clear or export the chat per your host's retention
  controls if that matters to you.

## Troubleshooting

- "No synced accounts found" → turn on cloud sync in the app and sync.
- "Insufficient scope" on a write → reconnect granting `write`, or
  stay read-only and use the portable ledger.
- Stale-looking figures → check the app's last sync time; connected
  reports always state their freshness basis.
- Repeated auth failures → check the server health endpoint, then
  retry; rate limiting returns "retry shortly" (never hammer it).
