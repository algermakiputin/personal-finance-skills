# Vercel `skills` CLI + skills.sh

Sources: vercel-labs/skills README + docs/commands.md + docs/agents.md,
skills.sh/docs, verified 2026-12-02.

## Install

Requires Node ≥22.20. No account or subscription (CLI is MIT open
source).

```bash
npx skills add <owner/repo> --skill <skill-name>
```

Repeat `--skill <skill-name>` for each skill you want — any of the 17
skills in the [catalog](../../README.md#the-skills), e.g. `--skill
budget-planner`. To install several at once, use `-s/--skill` with a
glob (see flags below). Unsure which to pick? Start with
`--skill personal-finance-guide`: one install that routes any money
question to the right specialist.

Project scope is the default (symlink); `-g` installs global. Useful
flags: `-a/--agent` and `-s/--skill` globs, `-l`, `--copy` (instead of
symlink), `--rename`, `--bypass-audit`. Private repos work via existing
git/`gh`/SSH credentials (optional `GITHUB_TOKEN`/`GH_TOKEN`).

## Management

`find`, `install` (restore `skills-lock.json`), `sync` (npm `skills`
field), `list`, `use`, `check`, `update`, `remove`, `init`.
`skills-lock.json` v2 records a computed hash per project skill
(modified/untracked/missing). Updates consult skills.sh audits (medium+
risk / Socket / warn-fail prompts unless `-y`).

## Agent mappings (75+)

claude-code → `.claude` / `~/.claude`; codex/cursor-project →
`.agents/skills`; cursor global → `~/.cursor/skills`; copilot →
`.agents` / `~/.copilot`, etc. skills.sh adds an
anonymous-install-telemetry leaderboard, routine audits, badges, and
packs. **UNVERIFIED:** audit methodology details, pack file format.
