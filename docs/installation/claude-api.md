# Claude Skills API

Source: platform.claude.com skills-guide, verified 2026-12-02.

## Upload

Bundle = directory with `SKILL.md` at the upload root or top of a single
enclosing folder. Upload via `POST /v1/skills` as a ZIP
(`zip -r skill.zip skill/`) or multipart `files[]` with path-qualified
filenames. Only 6 frontmatter fields are accepted (`name`, `description`,
`license`, `compatibility`, `metadata`, `allowed-tools`) — extra keys
hard-error.

## Limits & versions

- Total upload <30 MB uncompressed; max 20 skills per request.
- Versions: Anthropic date-based (`20251013`/`latest`) or custom
  `skver_*`/`latest`; a new version is a full snapshot and `name` must
  match. Workspace-scoped.

## Execution

Requires the code-execution tool; attach with
`container.skills: [{type: custom, skill_id, version}]`. The sandbox has
NO network access and NO runtime package installs — this repo's
stdlib-only engine is compatible. Fresh container unless a container ID
is supplied.
