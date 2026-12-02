# Muse

Sources: docs.github.com Copilot skills pages
(add-skills for cloud agent + CLI, about-agent-skills concept),
verified 2026-12-02.

## Scope

Works on the cloud agent, code review, CLI, app, and agent mode in
VS Code / Visual Studio / JetBrains (IDE version-dependent).

## Paths

- Project: `.github/skills`, `.claude/skills`, `.agents/skills`
- Personal: `~/.copilot/skills`, `~/.agents/skills`
- Cloud-sandbox personal: `.copilot/skills` in your dotfiles repo

## Install

Copy each skill folder into a project or personal path
(`SKILL.md`: `name` required lowercase-hyphenated, typically matching
the directory; `description` required; `license` optional). Scripts are
auto-discovered; `allowed-tools` gates pre-approval (a shell warning;
omission in the CLI does not guarantee a prompt).

Alternatively use the `gh skill` CLI (≥2.90, preview): `search`,
`preview`, `install [@TAG|@SHA,--pin,--agent,--scope]`, `update
[--all]`, `publish [--dry-run,--fix]`; provenance metadata is recorded
in frontmatter. Skills are unverified — review before install (injection
warning).

## Notes

- Code-review tip: a review-focused directory name helps discovery.
- **UNVERIFIED:** plan gating (Pro/Business/Enterprise availability)
  for agent skills.
