# OpenAI Responses API

Source: developers.openai.com/api/docs/guides/tools-skills, verified
2026-12-02.

## Upload

Agent Skills compatible: `SKILL.md` manifest + references/scripts/assets.
Upload the directory as multipart `files[]` or as a `.zip` with a single
top-level folder (`POST /v1/skills`).

## Limits

- Case-insensitive skill matching; exactly one skill.md per bundle;
  agentskills.io frontmatter validation.
- ZIP ≤50 MB, ≤500 files per version, uncompressed file ≤25 MB.
- Skill metadata is injected as user-prompt (not system) context.

## Execution

- Hosted shell: `tools[].environment.skills: [{type: skill_reference,
  skill_id, version}]`.
- Local shell: no `skill_reference`; uses `{name, description, path}`.
- Agents API: `capability_directories` (≤32, absolute in-sandbox paths,
  no `./..`).
