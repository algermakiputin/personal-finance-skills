# Distribution

## Canonical artifacts

Every release publishes the full build output (built by
`tooling/packaging/package.py`, never hand-assembled) — currently 37
files: one ZIP per skill, the all-skills bundle, one prompt kit per
topic skill, templates, manifest, and checksums:

| Files | For |
| ----- | --- |
| 17 × `<skill>.zip` | Native skill upload / local install (see README catalog) |
| `personal-finance-skills.zip` | All skills side by side (local / skills-CLI installs) |
| 16 × `chatgpt-*-kit.zip` | Manual prompt kits (copy-paste / Custom GPT) |
| `financial-templates.zip` | CSV templates + field guides |
| `manifest.json` | Versions, checksums, install map (also at `/skills/manifest.json`) |
| `SHA256SUMS` | Verification for all of the above |

Counts follow `tooling/packaging/package.py` (`SKILLS` + `KITS`); the
release workflow uploads `dist/*`, so new skills ship automatically.

Primary host: GitHub Releases
(`.../personal-finance-skills/releases/latest/download/<file>`).
The website links there; it never re-hosts different bytes.

## Verify

```bash
sha256sum -c SHA256SUMS
```

Keys/signing: none — verification is checksum-based against
the manifest published on both GitHub and huntervault.app. If the two
manifests ever disagree, treat the release as suspect and open an issue.

## Channels (what lives where)

- **GitHub repo** — source of truth: code, skills, docs, issues, releases.
- **huntervault.app/skills** — install pages rendered from the manifest.
- **skills.sh** — usage-ranked directory: no submission form, listing
  follows `npx skills add` installs. README carries the install-count
  badge; every release stays installable via
  `npx skills add <repo-url> --skill <name>`. An optional unlisted
  pack gives one-command collection installs for launch posts.
- **Other skills directories** — same rule as skills.sh: installed
  from the repo; we don't publish registry-only copies.
- **Prompt kits** — for chat surfaces without Skills support; clearly
  labeled "prompt kit, not a skill" inside and out.

## What we don't do

- No CDN mirrors with different bytes, no "mirror" download buttons.
- No email-gated downloads, no accounts, no telemetry-gated features.
- No version floating: every link names a file from a tagged release.
