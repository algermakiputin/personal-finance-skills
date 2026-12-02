# Hunter Vault MCP Server Audit

Audit of the existing deployed MCP server as a data provider for Personal
Finance Skills. Method: source read of `Huntervault/mcp-server/` plus a
live health check. No new MCP server is built; this integration reuses
what exists.

- Audit date: 2026-12-02. Source: `hunter-vault-mcp` v0.1.0
  (`Huntervault/mcp-server/`, zero npm dependencies, Node >= 22).
- Live check 2026-12-02: `GET https://mcp.huntervault.app/health` → 200
  `{"ok":true}`. Health proves the process answers, nothing more — it
  says nothing about auth, tools, or data.

## Architecture

Portable app core (`src/app.ts`, no Node-only imports) running two ways:
`node:http` (`src/server.ts`) and Cloudflare Workers (`src/worker.ts`,
`wrangler.toml`, custom domain `mcp.huntervault.app`). One process serves
both the MCP endpoint and the OAuth authorization server.

## Protocol and transport

- Streamable HTTP only: `POST /mcp` with JSON-RPC 2.0
  (`src/mcp.ts:handleMessage`). Methods: `initialize`, `ping`,
  `tools/list`, `tools/call` (single or batch; notifications return 202).
- Protocol versions spoken: `2025-06-18`, `2025-03-26`, `2024-11-05`
  (client version echoed when recognized, else default newest).
- Capabilities advertise `tools` only — no resources, no prompts.
- The health endpoint is **not** the MCP endpoint. Connect at
  `https://mcp.huntervault.app/mcp`.

## Authentication and scopes

- Production: `Authorization: Bearer` with either (a) the server's own
  OAuth access JWT (1-hour HMAC, `aud: hunter-vault-mcp`, issuer must
  match `MCP_PUBLIC_BASE_URL`, scope-aware) or (b) a Supabase user JWT
  validated live against `/auth/v1/user` (full scope; dev/back-compat
  path).
- Dev bypass exists (`HUNTERVAULT_ALLOW_DEV_AUTH=1` +
  `HUNTERVAULT_DEV_USER_ID`) with a loud startup warning; must never be
  enabled in production (see `docs/mcp-security-review.md`).
- Scopes: `read`, `write` (default grant `read write`). Write tools are
  refused without the `write` scope, enforced in `mcp.ts` before the
  tool runs. Tests cover a read-only grant being denied writes.
- OAuth authorization server (same process, enabled by
  `MCP_PUBLIC_BASE_URL` + `MCP_JWT_SECRET`): discovery documents,
  dynamic client registration for public clients, branded login (Google,
  Apple kill-switched at audit time, email fallback), consent screen,
  PKCE S256 authorization codes (10 min, single-use), token exchange +
  refresh rotation (opaque refresh tokens, SHA-256 hashed at rest, 30
  days). Token/code/rate tables are RLS-on with no permissive policies
  (service key only); expired rows are cleaned opportunistically.

## Data access

- Tools read/write Supabase PostgREST `cloud_*` tables (same tables as
  app sync: `user_id + uuid` keys, payload in `data` jsonb).
- Every read filters `user_id = authenticated user` and
  `deleted_at IS NULL`, paged at 1,000 rows; an empty user id throws
  rather than querying unscoped. Table names are allow-listed to
  `cloud_*`. Writes upsert on `(user_id, uuid)` with
  `resolution=merge-duplicates`, so retries with the same idempotency
  key cannot duplicate.
- The service-role key stays server-side; user identity comes from the
  validated token only — no client-provided user id is trusted.
- Shared Vault: app-side Smart Import is Personal-only and MCP tools
  scope to one `user_id`; no shared-vault role handling was found in
  the MCP server — treat shared data as out of scope until verified.

## Entitlements, limits, logging, errors

- No subscription/entitlement check was found in the MCP request path;
  the only gate is a Hunter Vault account with cloud sync on.
- Rate limits are per-IP (`/mcp`: 240/min) and per-user (120/min),
  stricter on OAuth endpoints, via an atomic `mcp_rate_limit` RPC with
  `429 + Retry-After: 60`. They fail open (3 s cap) so Supabase
  slowness never blocks login. Health/metadata are unlimited.
- Observability: `X-Request-ID` on every response, one JSON access line
  per request, stable warning codes. Tokens, codes, cookies, passwords,
  and user data are never logged; user refs truncate to 8 chars.
- Errors: JSON-RPC errors for protocol problems; tool failures return
  `isError: true` with the tool's message; input problems raise
  `ToolInputError` (reported, not a 500). Unknown tools/methods return
  standard JSON-RPC codes.

## Tool surface (detail: `docs/mcp-tool-inventory.md`)

7 reads (`get_account_summary`, `get_net_worth`, `get_spending_summary`,
`get_budget_progress`, `get_debt_summary`, `get_goal_progress`,
`get_upcoming_bills`) + 2 idempotent writes (`log_expense`,
`log_income`). All results are human-readable text (50-row cap with an
explicit `…and N more` marker). Writes insert one ledger row; account
balances recompute on every device at next sync, so a write cannot
desync money. No delete, transfer, budget, debt-payment, or goal tools
exist; the roadmap names safe-to-spend, period compare, 50/30/20, and
`record_debt_payment` as later additions.

## Freshness (offline-first caveat)

Only synced users are reachable — device-only data never leaves the
phone. Period/day keys are UTC (the server has no user timezone).
Currency comes per record (`currencyCode`, `UNSTAMPED` fallback); budget
rows carry no currency at all. Nothing in the tool output states the
last sync time, so connected reports must carry an explicit
possibly-stale disclaimer plus whatever sync metadata the host can
supply (see `mcp_freshness`).

## Platform compatibility (from repo docs, recheck at submission)

- Claude custom connector at `/mcp`: connected, reads + writes verified
  end to end (per `docs/mcp-launch-checklist.md`).
- ChatGPT developer mode: same URL/flow, still to verify at audit time.
- Directory listings (both): require public HTTPS, OAuth DCR+PKCE,
  accurate tool annotations, legal URLs, icon, reviewer account; OpenAI
  additionally needs org verification, domain token, test cases, video.
  Submission materials are checklist items, not done.

## Gaps and risks (for the skills)

1. Text-only tool outputs must be parsed (pinned formats; see
   `finance_core.providers`) with unparsed lines surfaced, never used.
2. Budget currency unknown; 50-row truncation; no sync timestamp.
3. No transfer/budget/debt-payment/goal writes — connected workflows
   must not promise them.
4. Cloud-tables RLS as defense-in-depth is still an open item in the
   integration plan; current isolation is code-level scoping.
5. Newest protocol version must be re-verified at directory submission.
