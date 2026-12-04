# Changelog

All notable changes to this project will be documented in this file.
Format follows [Keep a Changelog](https://keepachangelog.com/en/1.0.0/).

## [Unreleased]

### Added

- Skill `personal-finance-guide` 1.3.0: single front door that
  classifies any money question across the 16 specialists via
  deterministic keyword routing (`scripts/route.py`), with condensed
  per-skill playbooks, a routing-table reference, and a user
  cheat sheet. Upload one skill to cover budgeting, debt, spending,
  saving, and planning.

### Fixed

- Guide routes record-keeping ("log / record / track / add / save
  my spending", amounts with "paid with", receipts) to
  `personal-finance-manager` instead of misrouting payment-method
  mentions to debt payoff or "save" to savings goals.
- Saving-spending save order: every skill confirms and saves via the
  portable ledger (or the confirmed chat entry) first and offers the
  Hunter Vault connection only as an optional second step — never
  the first or only option, never "unsaved" only because Vault is
  not connected.

## [1.2.0] - 2026-12-03

Fourteen focused skills on the v0.3.0 engine (48 commands): the catalog
grows from 2 to 16 skills. P0 skills (`personal-finance-manager`,
`debt-payoff-planner`) unchanged apart from the vendored engine sync.

### Added

- Skills `budget-planner` (envelopes + household splits),
  `expense-analyzer` (period compare, recurring detection, annual
  rollup, net worth, offline spreadsheet parsing),
  `savings-planner` (goal allocation, emergency tiers), and
  `safe-to-spend` (bill-aware remainder, true-cost verdicts), each at
  version 1.2.0 with a hardened JSON CLI wrapper, an unchanged
  `ledger.py` copy, vendored `finance_core`, safety/methodology/
  fallback references, a worked walkthrough, ledger + connected-mode
  guides, and starter assets.
- Skills `household-finance` (equal/proportional/shares/custom
  splits, joint budgets), `financial-health-check` (ratio bands +
  net-worth snapshots), `subscription-auditor` (recurring detection,
  annualized costs, renewal calendars), `financial-habit-coach`
  (review rhythm, streaks-from-history, tiny next actions), and
  `gaming-hobby-finance` (fun-money envelopes, true-cost checks,
  save-up timelines), each at version 1.2.0 with the same packaging.
- Skills `financial-reset` (30-day minimums-first triage),
  `financial-year-review` (annual rollups, drift checks),
  `emergency-fund-planner` (1/3/6-month tiers), `purchase-affordability`
  (true-cost verdicts, save-up plans), and `net-worth-tracker` (dated
  snapshots, per-currency deltas), each at version 1.2.0 with the same
  packaging.
- Engine v0.3.0: `budget_envelopes`, `affordability_true_cost`,
  `health_bundle`, `household_split`, `goals_allocate`,
  `emergency_tiers`, `reset_plan`, `recurring_detect`,
  `review_cadence`, `annual_rollup`, `net_worth`, `period_compare`,
  `spreadsheet_parse`, `spreadsheet_bundle`, plus optional
  `upcoming_bills` on `safe_to_spend` (back-compatible). 48 commands.
- 14 CSV templates + field guides (one per new skill), 28
  engine-verified example conversations (15–42, synthetic data), 14
  per-skill evaluation scenarios (activation incl. negative case, one
  trap, no-exec fallback each), and an `activation-matrix.md` routing
  all 16 skills (positive/negative/overlap cases).
- 16-skill README table + "which skill?" router, generalized
  `<skill-name>` install patterns in `docs/installation/`, 16-skill
  catalog sections in the ChatGPT/Claude prompt kits.
- Validator `EXTRA_REQUIRED_REFS` + `SKILL_WRAPPERS` entries and
  packager `SKILLS` + one prompt kit per skill (16 kits) for all new
  skills; new website routes; generalized size limits.
- 136 new tests (280 total): `test_wave_c1.py` (82, engine + CLI)
  plus one engine-modules sync test, `test_wave_c2.py` (16),
  `test_wave_c3.py` (18), `test_wave_c4.py` (19) —
  frontmatter/disambiguation, content presence, wrapper CLI
  end-to-end, cross-command rejection.

## [1.1.0] - 2026-12-03

Persistence and connected-data release: the skills now support ongoing,
user-owned money management alongside one-off advice.

### Added

- Portable ledger (`finance_core.ledger`, schema v1): `my-finances/`
  workspaces (manifest/profile/accounts/transactions.csv/categories/
  budgets/debts/debt-payments/goals/bills/import-review/reports),
  inline + atomic file modes, revision-based staleness refusal,
  backups, idempotent adds, confirm-gated deletes, transfers excluded
  from income/spending, debt payments as one linked expense + payment
  log, reconcile/duplicate/monthly-report/validate/export, Hunter
  Vault + generic CSV import with mandatory review queue, v0→v1
  migration. 20 `ledger_*` CLI commands.
- Provider layer (`finance_core.providers`): conversation/file/
  spreadsheet/HunterVault-MCP abstraction with a common record shape;
  `mcp_normalize` parses all 9 Hunter Vault MCP 0.1.0 tool outputs
  with pinned formats (unparsed lines reported, never used),
  `mcp_scope` read/write gating, `mcp_freshness` sync warnings.
  4 `mcp_*` CLI commands. Scripts never open network connections.
- `scripts/ledger.py` wrapper in both skills (same hardening as the
  existing CLIs) + `references/ledger-guide.md` and
  `references/connected-mode.md` per skill; SKILL.md versions to 1.1.0.
- `docs/data-schema.md` (versioned schema + Hunter Vault
  compatibility), `docs/hunter-vault-mcp-audit.md`,
  `docs/mcp-tool-inventory.md` (9 tools + capability matrix),
  `docs/connected-finance-architecture.md`,
  `docs/mcp-security-review.md`,
  `docs/installation/mcp-connect.md` (connect/auth/test/disconnect/
  revoke), `docs/monetization-assessment.md`, `/integrations/*`
  website plan, persistence/connected eval scenarios, 2 new example
  conversations, fictional sample workspace.
- 61 new tests (144 total): ledger ops/CRUD/accounting, imports,
  file-mode safety (stale/corrupt/escape/backup), migration,
  multi-currency, MCP parsing/scopes/freshness.

### Security

- File mode touches only allowlisted workspace files inside the
  user-named directory (path confinement), validates before saving,
  refuses stale revisions, and keeps backups. CSV formula guards on
  export with round-trip restore. No network imports added; MCP audit
  records one P0 finding in the Hunter Vault repo (committed secrets —
  rotation required, values never quoted).

## [1.0.0] - 2026-12-03

First public release: two Agent Skills with a deterministic engine,
verified packaging, and full docs.

### Added

- Skills `personal-finance-manager` and `debt-payoff-planner`
  (`SKILL.md` + scripts/references/assets): 6-field spec frontmatter,
  trigger-rich descriptions, vendored `finance_core` engine, hardened
  JSON CLI wrappers (1 MiB stdin cap, 30k stdout cap, exit codes),
  safety/methodology/fallback reference docs, worked walkthroughs.
- `packages/finance-core` 0.1.0: deterministic `Decimal` engine, stdlib
  only, JSON in/out, 10 commands (normalize, cash_flow, savings_rate,
  dti, emergency_coverage, budget_allocation, safe_to_spend,
  savings_timeline, debt_simulate, debt_compare); fixed snowball /
  avalanche conventions, rollover invariant, honest `non_amortizing`
  state, multi-currency guard, rounding config.
- 8 CSV templates + `.md` field guides (formula-injection safe):
  monthly-budget, expense-tracker, debt-inventory, payoff-schedule,
  savings-goal, emergency-fund, bill-calendar, financial-review.
- 12 worked example conversations (synthetic data, engine-verified
  figures), datasets + reports stubs, 5 evaluation scenarios + scoring
  rubrics (activation, understanding, engine honesty, distress/privacy,
  fallback/injection).
- Prompt kits `prompts/chatgpt` + `prompts/claude` (system-prompt,
  project-instructions, install alternatives; no one-click claims).
- Per-platform install guides `docs/installation/` (9 surfaces, every
  claim sourced + dated, UNVERIFIED items marked).
- Tooling: `tooling/validation/validate.py` (frontmatter / structure /
  refs / scripts / vendored drift / CSV / secrets / size gate),
  `tooling/build/vendor.py` (sync/check/check-deps),
  `tooling/packaging/package.py` (reproducible ZIPs, website-ready
  manifest, SHA256SUMS, skill-vs-kit layouts).
- `dist/`: 6 ZIPs + `manifest.json` + `SHA256SUMS`, checksums verified,
  rebuild byte-identical (see `docs/release-verification.md`).
- CI: tests matrix (3.10–3.13), validate-skills, package (+ checksum +
  reproducibility gates + artifacts), tag-triggered release,
  weekly security scan; Dependabot for actions + pip.
- Docs: research, platform-compatibility, architecture,
  implementation-plan, financial-methodology, website-integration,
  measurement-plan, future-MCP ADR, expansion guide, release
  verification; README, CONTRIBUTING, SECURITY, PRIVACY, CODE OF
  CONDUCT; marketing copy + launch drafts.
- 83 tests (`tests/`): engine precision/edges, skill packaging, CLI
  end-to-end, CSV safety, validator/vendor/packaging coverage.

### Security

- Engine and skills are offline, stdlib-only, zero runtime deps; no
  telemetry, no dynamic exec, no shell-from-data; stdin/stdout caps;
  CSV formula-injection neutralization; secret-pattern gate in CI.

[1.2.0]: https://github.com/algermakiputin/personal-finance-skills/releases/tag/v1.2.0
[1.1.0]: https://github.com/algermakiputin/personal-finance-skills/releases/tag/v1.1.0
[1.0.0]: https://github.com/algermakiputin/personal-finance-skills/releases/tag/v1.0.0
