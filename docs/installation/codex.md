# Muse

Sources: learn.chatgpt.com/docs/build-skills +
developers.openai.com/plugins/build/skills, verified 2026-12-02.

## Paths

- Repo: `$CWD/.agents/skills` + parents up to `$REPO_ROOT/.agents/skills`
- User: `$HOME/.agents/skills`
- Admin: `/etc/codex/skills`
- System: bundled (`skill-creator`, `skill-installer`, default-on)

Symlinked folders are followed; same-name skills are both listed (no
merge). Discovery list is capped (~2% of context or 8000 chars;
descriptions shorten first, with a warning if any are omitted).

## Install

Copy each skill folder into repo or user scope, or run
`$skill-installer <name>` for curated skills. Author with
`$skill-creator`. Invoke with `$<name>` or implicitly by task match.

## Notes

- Optional `agents/openai.yaml` adds UI metadata, invocation policy, and
  MCP tool dependencies (streamable_http).
- A skill complements an MCP server: server = live data/auth/actions,
  skill = sequences/decisions/output requirements.
- **UNVERIFIED:** plan/account requirements for skills.
