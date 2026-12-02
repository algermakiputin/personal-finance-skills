# Distribution

## Canonical artifacts

Every release publishes these 8 files (built by
`tooling/packaging/package.py`, never hand-assembled):

| File | For |
| ---- | --- |
| `personal-finance-manager.zip` | Native skill upload / local install |
| `debt-payoff-planner.zip` | Native skill upload / local install |
| `personal-finance-skills.zip` | Both skills (local / skills-CLI installs only) |
| `chatgpt-personal-finance-kit.zip` | Manual prompt kit (copy-paste / Custom GPT) |
| `chatgpt-debt-payoff-kit.zip` | Manual prompt kit (copy-paste / Custom GPT) |
| `financial-templates.zip` | CSV templates + field guides |
| `manifest.json` | Versions, checksums, install map (also at `/skills/manifest.json`) |
| `SHA256SUMS` | Verification for all of the above |

Primary host: GitHub Releases
(`.../personal-finance-skills/releases/latest/download/<file>`).
The website links there; it never re-hosts different bytes.

## Verify

```bash
sha256sum -c SHA256SUMS
```

Keys/signing: none in v1.1.0 — verification is checksum-based against
the manifest published on both GitHub and huntervault.app. If the two
manifests ever disagree, treat the release as suspect and open an issue.

## Channels (what lives where)

- **GitHub repo** — source of truth: code, skills, docs, issues, releases.
- **huntervault.app/skills** — install pages rendered from the manifest.
- **Skills directories** (skills.sh etc.) — installed from the repo via
  `npx skills add <repo-url>`; we don't publish registry-only copies.
- **Prompt kits** — for chat surfaces without Skills support; clearly
  labeled "prompt kit, not a skill" inside and out.

## What we don't do

- No CDN mirrors with different bytes, no "mirror" download buttons.
- No email-gated downloads, no accounts, no telemetry-gated features.
- No version floating: every link names a file from a tagged release.
