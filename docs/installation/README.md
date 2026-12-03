# Installation Guides

Per-platform install instructions for every skill in the
[catalog](../../README.md#the-skills) (16 skills; substitute
`<skill-name>` in each guide). Every claim carries source +
verification date (2026-12-02, from prior research evidence). Items
that could not be verified are marked **UNVERIFIED**.

| Guide | Platform |
| ----- | -------- |
| `claude-code.md` | Claude Code (local CLI) |
| `claude-ai.md` | claude.ai app (ZIP upload) |
| `claude-api.md` | Claude Skills API |
| `chatgpt.md` | ChatGPT workspace skills |
| `openai-api.md` | OpenAI Responses API |
| `codex.md` | Muse |
| `cursor.md` | Cursor |
| `copilot.md` | Muse |
| `skills-cli.md` | Vercel `skills` CLI + skills.sh |

General notes:

- All skills are stdlib-only Python 3.9+ with no network calls, so they
  run in sandboxed and offline execution environments.
- `SKILL.md` frontmatter uses only the 6 spec fields (`name`,
  `description`, `license`, `compatibility`, `metadata`,
  `allowed-tools` omitted) so uploads validate on Anthropic and OpenAI
  surfaces that hard-error on extra keys.
- Custom skills do NOT sync across vendor surfaces — install once per
  surface you use.
