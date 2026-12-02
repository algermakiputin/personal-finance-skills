# Install Alternatives — ChatGPT

No one-click install exists for these skills on ChatGPT. Pick one path:

## Option A: ChatGPT Skills (workspace only)

Available on **Business / Enterprise / Healthcare / Edu** workspaces,
subject to admin settings (Skills tab in the sidebar; admin must enable
skills + uploading/installing). Steps: Plugins sidebar → Skills tab →
Upload from computer → select the skill ZIP (see `docs/installation/`).
Uploads are scanned (may show Needs Review / Blocked). Verified from
help.openai.com article 20001066, 2026-12-02.

## Option B: Custom GPT (manual, any paid plan with GPT creation)

1. Create a GPT → paste `prompts/chatgpt/system-prompt.md` as the
   instructions.
2. Upload the template CSVs as knowledge files (optional).
3. Tell users all figures are estimates unless code execution is on.

## Option C: Project + copy-paste (manual, no setup)

1. Create a Project → paste `project-instructions.md` into its
   instructions.
2. Start each chat by pasting `system-prompt.md`.
3. Paste figures or template rows per conversation.

## Option D: API / Responses API (developers)

Upload the skill directory via multipart `files[]` or a ZIP with a
single top-level folder (`POST /v1/skills`); reference it with
`skill_reference` in a hosted shell, or mount it via
`capability_directories` (≤32) in a local shell. Limits: ZIP ≤50 MB,
≤500 files/version, file ≤25 MB. Verified from
developers.openai.com/api/docs/guides/tools-skills, 2026-12-02.
