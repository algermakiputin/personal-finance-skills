# Naming Validation (2026-12-02)

Direct checks performed for the `personal-finance-skills` identity.
No separate domain registered; nothing published.

## Registry results

| Check | Result |
|---|---|
| `github.com/algermakiputin/personal-finance-skills` | 404 — free (repo not yet created) |
| PyPI `personal-finance-skills` | 404 — free |
| npm `personal-finance-skills` | 404 — free |
| Exact web search `"personal-finance-skills"` | **Collision found (see below)** |
| USPTO / EUIPO trademark screen | Not performed — needs a legal check before launch |

## Collision: skilldb.dev/personal-finance-skills

`https://skilldb.dev/skills/personal-finance-skills` already publishes an
11-document prompt collection under the name "Personal Finance Skills
for AI Agents" (installable via `skilldb add personal-finance-skills`,
topics: budgeting, credit score, debt management, emergency fund,
estate planning, …). It is Markdown-only guidance, not a calculation
engine — different product, identical name on a skills directory.

Adjacent taken names (from earlier research): skill `personal-finance`
(genspark-ai/genoffice, popular), `afrexai-personal-finance`,
`personal-cfo`, `finance_skills` collections.

## Assessment and recommendation

- **Keep** the repository name `personal-finance-skills`: GitHub, PyPI,
  and npm are free, and the skill ids `personal-finance-manager` /
  `debt-payoff-planner` do not collide with known entries.
- **Differentiate on directories**: list as "Personal Finance Skills
  (by Hunter Vault)" with the deterministic-engine positioning; never
  claim to be the skilldb collection, and pick directory slugs with an
  owner prefix where supported.
- **Before launch**: run a USPTO/EUIPO trademark screen and re-check
  skills.sh / marketplaces for new same-name entries; record results
  here.
