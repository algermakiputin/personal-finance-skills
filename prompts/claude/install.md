# Install Alternatives — Claude

No one-click install exists for these skills on Claude surfaces. Pick
one path (all claims verified 2026-12-02; see `docs/installation/`):

## Option A: Claude Code (local, recommended for exact math)

Copy or symlink each skill folder into scope and restart the session:

- Personal: `~/.claude/skills/personal-finance-manager/`,
  `~/.claude/skills/debt-payoff-planner/`
- Project: `.claude/skills/<skill-name>/` (committed, works in Cowork
  and cloud sessions; `~/.claude/skills/` does NOT sync there)

Requires Python 3.9+ on the machine. Invoke with `/personal-finance-manager`
or let the agent auto-activate on budgeting/debt questions.

## Option B: claude.ai custom skills (ZIP upload)

Customize → Skills → Add/Create skill → Upload a skill. The ZIP must
contain the skill folder as its root (folder name matches skill `name`;
`SKILL.md` inside). Requires code execution enabled (Settings →
Capabilities → "Create and edit files"; Teams/Enterprise need an org
owner to enable it). Custom skills do NOT sync across claude.ai / API /
Code — install per surface.

## Option C: Claude Skills API (developers)

`POST /v1/skills` with the skill dir as a ZIP (`skill.zip`) or multipart
`files[]` (path-qualified names). Limits: <30 MB uncompressed, ≤20
skills/request. Attach via `container.skills` with a code-execution
tool; the sandbox has no network and no runtime installs (our stdlib-only
engine is compatible).

## Option D: Copy-paste prompts (no install)

Paste `prompts/claude/system-prompt.md` as the first message and
`project-instructions.md` into Project instructions. Works anywhere;
figures are hand-computed ESTIMATES unless code execution runs the
bundled scripts.
