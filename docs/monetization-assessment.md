# Monetization Assessment: MCP Access (recommendation, no implementation)

Question: should Hunter Vault's MCP access be free, bundled with cloud
sync, or gated behind a paid tier (Hunter Pass or other)? This doc
recommends; **no pricing or entitlement change is implemented** and none
ships without explicit approval. The AI skills themselves stay free and
open source regardless.

## Facts at audit time (2026-12-02)

- The MCP request path has no entitlement check: any authenticated user
  with cloud sync on can use all 9 tools. Usage is bounded by
  per-IP/per-user rate limits, not by plan.
- Marginal cost per user is small (PostgREST reads over already-synced
  rows, capped lists, no heavy compute), but support/attribution costs
  for directory listings are real (reviewer accounts, OAuth upkeep).
- Directory rules restrict in-tool self-promotion: installs come from
  the listing itself, so the MCP surface cannot be a paywall nag
  without risking delisting.

## Options

1. **Free for all authenticated users.** Lowest friction, most
   directory appeal, aligned with "skills are free". Risk: support
   load from free users; no direct return.
2. **Included with cloud sync (recommended).** MCP reads the cloud
   tables, so requiring sync is honest framing, not a paywall: users
   who sync get connected AI as part of sync. If sync itself is ever
   paid, MCP inherits that tier without new gates.
3. **Gated behind Hunter Pass / paid tier.** Direct return, but adds
   authz complexity (entitlement checks in the MCP path, plan-aware
   error messages), risks directory friction ("connect then pay"
   surprises), and undercuts the acquisition loop the listings exist
   for.

## Recommendation

Ship listings with option 2 semantics: free for any synced account,
documented as "connected AI included with cloud sync". Revisit only if
abuse/support costs materialize, and then prefer rate-tiering over
tool-gating (keep reads open; throttle heavy users). Never gate
read-only financial *visibility* of a user's own data behind a new
paywall without clear in-app messaging first.
