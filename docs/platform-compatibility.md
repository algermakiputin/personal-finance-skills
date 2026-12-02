# Platform Compatibility

Every claim carries source + verification date. **UNVERIFIED** marks claims
that could not be confirmed from primary sources.

## Install-path / packaging matrix

| Platform | Project scope | User scope | Packaging / limits | Source + date |
| --- | --- | --- | --- | --- |
| Agent Skills spec | `.agents/skills` convention | client-specific dir | `SKILL.md` + scripts/references/assets; spec mandates no install locations | agentskills.io/specification.md + client-implementation guide, 2026-12-02 |
| Claude Code | `.claude/skills/` (+ nested, `--add-dir`, plugin skills) | `~/.claude/skills/` | Live file-watch; enterprise > personal > project; Cowork/cloud sessions do NOT read `~/.claude/skills` | code.claude.com/docs/en/skills, 2026-12-02 |
| Claude API | n/a (workspace-scoped upload) | n/a | ZIP (`skill.zip`) or multipart `files[]`; <30 MB uncompressed; ≤20 skills/request; versions `skver_*`/`latest`; sandboxed, no network, no runtime installs | platform.claude.com skills-guide, 2026-12-02 |
| claude.ai app | n/a | ZIP upload via Customize > Skills | ZIP root must be the skill folder; code execution must be enabled; plan-gated creation features | support.claude.com article 12512198 + platform overview, 2026-12-02 |
| OpenAI Responses API | `capability_directories` (≤32, absolute in-sandbox) | n/a | Multipart `files[]` or ZIP with single top-level folder; ZIP ≤50 MB, ≤500 files/version, file ≤25 MB; `skill_reference` in hosted shell | developers.openai.com/api/docs/guides/tools-skills, 2026-12-02 |
| ChatGPT | workspace-shared skills | upload from computer | Business/Enterprise/Healthcare/Edu only; admin permission gates; uploads scanned (Needs Review/Blocked) | help.openai.com article 20001066, 2026-12-02 |
| Codex | `$CWD/.agents/skills` + parents to root | `$HOME/.agents/skills`, `/etc/codex/skills` (admin) | Symlinks followed; discovery list capped ~2% ctx or 8000 chars; `$skill-installer` | learn.chatgpt.com/docs/build-skills + developers.openai.com/plugins/build/skills, 2026-12-02 |
| Cursor | `.agents/skills/`, `.cursor/skills/` | `~/.agents/skills/`, `~/.cursor/skills/` | Fallbacks `.claude/skills/`, `.codex/skills/` (+ home); Sync Skills for Cloud Agents syncs ONLY `~/.cursor/skills` | cursor.com/docs/skills → docs.grok.com/build/agents-window/skills, 2026-12-02 |
| Copilot | `.github/skills`, `.claude/skills`, `.agents/skills` | `~/.copilot/skills`, `~/.agents/skills` | `gh skill` CLI (≥2.90, preview): search/install/update/publish; skills unverified | docs.github.com copilot skills pages, 2026-12-02 |
| Vercel skills CLI | project default (symlink) | `-g` global | `npx skills add <repo> --skill <name>`; Node ≥22.20; `skills-lock.json` v2 hashes; 75+ agent mappings | vercel-labs/skills README + docs, skills.sh/docs, 2026-12-02 |

## Frontmatter compatibility

- Spec + OpenAI: `name` + `description` required, `license` /
  `compatibility` / `metadata` / `allowed-tools` optional.
- Anthropic surfaces (claude.ai, Skills API, `package_skill.py`) accept
  ONLY those 6 fields — extra keys hard-error; `name` ≤64 chars,
  lowercase/numbers/hyphens, no `anthropic`/`claude`; `description`
  non-empty ≤1024 chars, no XML tags.
  Source: platform.claude.com + code.claude.com, 2026-12-02.
- Claude Code extensions (all optional): `disable-model-invocation`,
  `user-invocable`, `disallowed-tools`, `model`, `effort`, `context:fork`,
  hooks, paths, shell, argument-hint, `when_to_use`, dynamic injection.
  Source: code.claude.com/docs/en/skills, 2026-12-02.
- Cursor documents `paths`, `disable-model-invocation`, `icon`, `color`,
  `metadata` (no `license`/`compatibility`/`allowed-tools` documented).
- This repo's `SKILL.md` files use ONLY the 6 spec fields so they validate
  everywhere; platform extensions are intentionally avoided.

## Execution environment

- Claude API container: no network, no runtime package install, fresh
  container unless ID given — our stdlib-only engine is compatible.
- Claude Code / Codex / Cursor / Copilot local: full machine access;
  scripts run with user privileges — review before install.
- ChatGPT / claude.ai: sandboxed with plan- and settings-dependent
  network access.

## UNVERIFIED items

- Cursor standalone official docs + plan limits (redirect to Grok docs
  observed 2026-12-02; third-party "no plan limit" claim UNVERIFIED).
- claude.ai ZIP caps; help-page "200 characters maximum" description
  conflicts with 1024-char API/spec limit (possibly stale text).
- ChatGPT UI upload layout/size caps (API limits may not apply to UI).
- Copilot plan gating for agent skills.
- Codex plan/account requirements for skills.
- skills.sh audit methodology details and pack file format.
