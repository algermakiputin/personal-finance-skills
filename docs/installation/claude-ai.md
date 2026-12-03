# claude.ai App

Sources: support.claude.com article 12512198 + platform overview,
verified 2026-12-02.

## Install (ZIP upload)

1. Zip each skill you want with the skill folder as root
   (replace `<skill-name>` with any of the 16 skills in the
   [catalog](../../README.md#the-skills)):
   `cd skills && zip -r <skill-name>.zip <skill-name>/`
2. Customize → Skills → Add/Create skill → Upload a skill.
3. Enable code execution: Settings → Capabilities → "Create and edit
   files" (individual plans). Team/Enterprise: the org owner must enable
   it.

## Notes

- Plans: Free/Pro/Max/Ultra/Team/Enterprise; creation features are
  plan-gated (e.g. screen-record creation only on Pro/Max/Ultra/Team,
  Mac Cowork). Network access varies by settings.
- Custom skills do NOT sync across claude.ai / API / Code.
- **UNVERIFIED:** claude.ai ZIP size/file-count caps; the help page's
  "200 characters maximum" description conflicts with the 1024-char
  API/spec limit (possibly stale text).
