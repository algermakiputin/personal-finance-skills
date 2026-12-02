# Cursor

Source: cursor.com/docs/skills → docs.grok.com/build/agents-window/skills
(redirect observed 2026-12-02; page brands "Grok Build" but documents
`.cursor` paths).

## Paths

- Project: `.agents/skills/`, `.cursor/skills/`
- User: `~/.agents/skills/`, `~/.cursor/skills/`
- Compatibility fallbacks: `.claude/skills/`, `.codex/skills/`,
  `~/.claude/skills/`, `~/.codex/skills/`
- Recursive discovery, including nested/monorepo scoping.

## Install

Copy each skill folder into project or user scope. Invoke manually with
`/` in Agent chat; `scripts/` run via relative paths in any language
(requires Python 3.9+ locally for these skills). Teams publish via the
plugin marketplace; Sync Skills for Cloud Agents syncs ONLY
`~/.cursor/skills` (Teams/Enterprise admin toggle).

## Frontmatter

`name` + `description` required (`name` must match the folder); optional
`paths` (globs), `disable-model-invocation`, `icon`, `color`, `metadata`
(no `license`/`compatibility`/`allowed-tools` documented — ours are
ignored harmlessly).

## UNVERIFIED

Cursor standalone official docs + plan limits (redirect to Grok docs
observed; third-party "no plan limit" claim UNVERIFIED).
