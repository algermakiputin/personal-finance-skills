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

## Re-check 2026-12-03 (pre-directory push)

- `skills.sh/algermakiputin/personal-finance-skills`: 404 — not listed
  yet (expected: skills.sh ranks by install telemetry, so listing
  follows installs; there is no submission form).
- Same-name scan: no new `personal-finance-skills` collection found.
  Adjacent finance skills observed (`finance-manager`,
  `personal-finance-coach`, `personal-cfo`, `personal-finance`) — no
  id collisions with this repo's 17 skill ids.
- skilldb.dev collision from 2026-12-02 still stands; keep the
  "Personal Finance Skills (by Hunter Vault)" differentiation.
- USPTO / EUIPO trademark screen: still not performed — owner action
  before launch.

## Re-check 2026-12-04 (front-door rename)

Renamed the front-door skill `personal-finance-router` →
`personal-finance-tracker` (unreleased, 1.3.0). Collision scan for the
new id before launch:

| Check | Result |
|---|---|
| PyPI `personal-finance-tracker` | **TAKEN** — a published MCP server for tracking personal expenses/income/budgets (SQLite). Directly adjacent product, exact id match. |
| npm `personal-finance-tracker` | **TAKEN** — package page exists (web app for managing finances). |
| Exact web search `"personal-finance-tracker"` | **Crowded** — many GitHub app repos under this name, plus several "Personal Finance Tracker" titled agent skills (ClawHub/OpenClaw: `@orchune/personal-finance`, `aka-anoop/personal-finance`, `spotsccc-finance`; a cliptics template at `.claude/skills/personal-finance-tracker.yml`). No `skills.sh` exact-slug hit confirmed. |
| Exact web search `"personal-finance-guide"` | Clear — generic blog/guide content only, no skill, package, or repo collisions found. |

Assessment: `personal-finance-tracker` collides on both package
registries and shares its display name with several adjacent finance
skills; it also sits close to this repo's own `net-worth-tracker`
and misdescribes the front door (it routes and guides, it does not
persist or track anything itself). `personal-finance-guide` is clear
on all checks and matches the skill's guide-from-the-playbook wording.
Recommendation: rename the front door to `personal-finance-guide`
before launch. Owner approved 2026-12-04 — renamed, `guide` id clear
on all checks above.
