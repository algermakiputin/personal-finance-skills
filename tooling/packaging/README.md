# Packaging tooling

`package.py` builds reproducible `dist/` artifacts. Stdlib only.

```bash
python3 tooling/packaging/package.py
SOURCE_DATE_EPOCH=$(date +%s) python3 tooling/packaging/package.py  # custom mtime
```

Outputs: `personal-finance-manager.zip`, `debt-payoff-planner.zip`
(native skills, each a single top-level folder with `SKILL.md` at its
root — the layout claude.ai, ChatGPT, and both Skills APIs require),
`personal-finance-skills.zip` (both skills side by side for local /
skills-CLI installs only, never for single-skill uploads),
`chatgpt-personal-finance-kit.zip` and `chatgpt-debt-payoff-kit.zip`
(manual prompt kits: prompts + templates + examples, no `SKILL.md`,
figures are ESTIMATES without code execution),
`financial-templates.zip`, website-ready `manifest.json` (skills, kits,
checksums, install map, routes), and `SHA256SUMS`.

Reproducibility: sorted entries, fixed mtime (`SOURCE_DATE_EPOCH`,
default 2026-12-03T00:00:00Z), fixed 644 perms, `ZIP_DEFLATED` level 9.
Verify with `cd dist && sha256sum -c SHA256SUMS`.
