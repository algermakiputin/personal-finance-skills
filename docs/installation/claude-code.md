# Claude Code

Source: code.claude.com/docs/en/skills, verified 2026-12-02.

## Paths

- Personal: `~/.claude/skills/<skill-name>/`
- Project: `.claude/skills/<skill-name>/` (also nested `<subdir>/`,
  `--add-dir` dirs, plugin `<plugin>/skills/` as `/plugin:skill`)
- Precedence: enterprise > personal > project. Live file-watch; no
  restart needed after edits.

## Install

Repeat for each skill you want (replace `<skill-name>` with any of the
16 skills in the [catalog](../../README.md#the-skills)):

```bash
cp -r skills/<skill-name> ~/.claude/skills/
```

For project scope, copy into `.claude/skills/` and commit — Cowork and
cloud sessions do NOT read `~/.claude/skills`, so committed project
skills (or claude.ai-synced skills) are required there.

## Invoke

`/<skill-name>` (e.g. `/budget-planner`), or automatic
activation on matching money questions. Full machine access: scripts run
with user privileges — review before install. Requires Python 3.9+.
