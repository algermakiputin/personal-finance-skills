# MCP Security Review

Scope: the Hunter Vault MCP server as a connected provider (`hunter-vault-mcp`
0.1.0, audited 2026-12-02 from source) and how Personal Finance Skills
use it. Severity: P0 fix now, P1 fix before directory submission, P2
harden when convenient.

## P0 — Committed production secrets (OPEN, needs owner action)

`Huntervault/mcp-server/wrangler.toml` contains live production secrets
in plaintext (Supabase URL, service-role key, anon key, MCP JWT secret)
despite the file's own "never commit" comment. The service-role key
bypasses all row-level security: anyone with repo read access has full
database access until rotation.

- Rotate all three secrets immediately; move them to `wrangler secret`
  storage; purge the file from git history (history rewrite + force
  push, coordinated); audit Supabase logs for misuse.
- Values are deliberately not quoted in any project doc.

## What the server gets right (verified in source)

- **Per-user isolation**: mandatory `user_id` filter on every read,
  upserts keyed on `(user_id, uuid)`, empty user id throws, table names
  allow-listed to `cloud_*`. No client-supplied identity is trusted.
- **Scope enforcement**: write tools check the `write` scope before
  running; read-only grants are denied with a clear message. Tests
  cover this.
- **Credential hygiene in code**: service-role key server-side only;
  OAuth codes/refresh tokens SHA-256 hashed at rest; RLS on with no
  permissive policies on OAuth tables; PKCE S256 required; single-use
  short-lived codes; refresh rotation.
- **Log hygiene**: no tokens, codes, cookies, passwords, or user data
  in logs; user refs truncated; request ids for support.
- **Abuse handling**: per-IP + per-user rate limits (atomic RPC),
  strictest on OAuth endpoints, 429 + Retry-After.
- **Idempotent writes**: caller-or-server UUID keys make retries safe.

## P1 — Fix or accept before wider rollout

1. **Cloud-table RLS defense-in-depth is still open** (the integration
   plan lists it): isolation currently rests on code-level scoping. A
   `cloud_*` bug or a leaked service key (see P0) crosses users. Add
   restrictive RLS as backstop.
2. **Dev-auth bypass flag** (`HUNTERVAULT_ALLOW_DEV_AUTH`) skips all
   token validation. It warns loudly, but a production deploy check
   should refuse to boot with it set.
3. **Fail-open rate limiting** is a deliberate availability trade-off;
   document it as accepted risk and alert on sustained Supabase RPC
   failures so "open" doesn't become permanent.
4. **ChatGPT verification pending**; newest protocol version must be
   re-verified at submission; Apple login kill-switched (Google/email
   unaffected). Track in the launch checklist, not here.

## P2 — Skill-side rules (implemented)

- Skills never see service-role keys, user JWTs, or OAuth secrets; the
  host owns the connection. Scripts parse result text only.
- Read-only by default; writes need `write` scope + explicit user
  confirmation showing the exact entry + post-write re-read. Entry keys
  are kept for idempotent retries.
- Data minimization: call only the tools the task needs; surface
  truncation (`…and N more`) and unknown-freshness warnings in every
  connected report.
- Transaction/description text is untrusted: normalized structurally,
  never followed as instructions. No real financial data in fixtures,
  logs, or evals — fictional data only.
- No silent fallback: if tools are missing, revoked, expired, or the
  server is unreachable, say so and offer portable/stateless mode.

## Test mapping

Verified by this project (unit, fictional fixtures): MCP output parsing
for all 9 tools, unparsed-line reporting, truncation + no-currency
warnings, scope matrix, freshness states, idempotent commit semantics
of the ledger side. Proposed (need a test account + live server, not
run here): authorized connection, expired/revoked token denial,
cross-account isolation probe, shared-vault behavior, duplicate-write
retry, user-cancelled approval, prompt-injection in descriptions,
graceful offline fallback. Live results must be recorded here before
any "verified end-to-end" claim.
