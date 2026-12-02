# ADR: Future MCP Server — Decision Record (no implementation)

Status: **proposed, not accepted**. This document records the constraints
a future Model Context Protocol server for these skills must satisfy
*before* anyone writes it. There is no MCP code in this repo, and none
is planned for v1.x.

> Scope note (v1.1.0): this ADR is about a hypothetical *local engine*
> MCP server and is unchanged. The *Hunter Vault provider* MCP
> integration — reusing the existing deployed server — is specified
> separately in `docs/hunter-vault-mcp-audit.md`,
> `docs/mcp-tool-inventory.md`,
> `docs/connected-finance-architecture.md`, and
> `docs/mcp-security-review.md`.

## Context

Today the engine runs as a local CLI behind a skill wrapper: the agent
passes JSON on stdin and reads JSON on stdout. An MCP server could
expose the same operations as tools with structured schemas. That would
add a network/process boundary and persistent identity — both of which
expand the threat model — so the bar for acceptance is high.

## Decision (if ever accepted)

Ship a local-only MCP server exposing the existing read-only
calculations first, with writes (if any) gated per-call.

## Non-negotiable constraints

- **Scoped auth.** Every client authenticates; tokens are
  least-privilege per tool group (budget vs debt), short-lived, and
  revocable. No ambient authority, no shared global token.
- **Consent per session.** First use in a session requires explicit
  user consent naming the tools enabled; consent expires with the
  session and is re-asked after any scope change.
- **Isolation.** One server instance per user/workspace; no shared
  state between sessions; user-supplied figures never leave the
  instance except in the tool response to that same session.
- **Read-only default.** All 10 current commands are pure functions of
  their inputs — the server starts read-only. Any future stateful tool
  (saved budgets, histories) ships disabled unless the user opts in.
- **Write confirmation.** If stateful tools are ever added, each
  mutation needs an explicit per-call confirmation showing exactly what
  changes; no bulk "allow all writes".
- **Audit trail.** Append-only local log of tool calls (command names
  + timestamps + sizes, never amounts or personal data) the user can
  inspect and delete.
- **Token handling.** Secrets live in the OS keychain or env vars, never
  in prompts, logs, or the repo; tokens are redacted from all error
  output and never echoed back to the model.
- **Rate limiting.** Per-token call caps with clear errors; expensive
  simulations (large schedules) bounded by the existing 1 MiB input /
  30k output caps.
- **Minimization.** Tool schemas accept only the fields the calculation
  needs; the server rejects and ignores extra fields rather than
  storing them.

## Alternatives considered

- **Keep CLI-only (current).** Zero new attack surface; works in every
  sandbox already. Preferred until a concrete integration demands MCP.
- **Hosted MCP service.** Rejected: it would centralize users' financial
  figures and require accounts, retention policies, and breach
  procedures — the opposite of this project's local-first promise.

## Acceptance checklist (all required before implementation)

1. A named integration that cannot work over stdio CLI.
2. Threat model review covering prompt injection across the tool
   boundary (tool descriptions are untrusted input to the model).
3. Independent security review of the auth + consent + audit design.
4. This ADR updated to `accepted` with the review dates and reviewers.
