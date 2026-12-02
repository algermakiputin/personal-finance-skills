# Implementation Plan

## v1.1.0 — Persistence + connected data (this change)

- [x] `finance_core.ledger` (schema v1 workspaces, 20 commands) +
      `finance_core.providers` (4 commands), vendored into both skills.
- [x] `scripts/ledger.py` wrappers + ledger/connected-mode references;
      SKILL.md 1.1.0.
- [x] Data schema doc, MCP audit/inventory/architecture/security docs,
      mcp-connect guide, monetization assessment, `/integrations/*` plan.
- [x] Sample workspace, 2 example conversations, persistence/connected
      eval scenarios, 61 new tests, repackaged dist + checksums.

## Phase 1 — Foundation

- [x] Repo scaffold: root docs, skills stubs, prompts, templates,
      examples, evaluations, tests, tooling, docs, marketing, dist,
      GitHub workflows + issue templates.
- [x] `finance_core` engine: money, budget, debt, JSON CLI.
- [x] Unit tests covering precision, rounding, normalization, interest,
      zero/invalid/negative/missing inputs, multi-debt, final payment,
      insufficient/non-amortizing debt, currency consistency, promos.
- [x] Docs: research, platform-compatibility, architecture,
      implementation-plan, financial-methodology.

## Phase 2 — Skill depth

- Worked `references/` guides (budget walkthrough, debt walkthrough).
- CSV import mapping tables for common bank formats.
- `assets/` report templates (Markdown + spreadsheet-safe CSV).
- Prompt packs with golden examples.

## Phase 3 — Evaluation

- Scenario suites + scoring rubrics with pass thresholds.
- Regression harness comparing engine JSON against golden files.
- Cross-platform install smoke tests (Claude Code, Codex, Copilot).

## Phase 4 — Release

- Direct github.com name search + PyPI/npm availability check.
- Legal trademark screen (USPTO/EUIPO) — currently UNVERIFIED.
- `tooling/packaging` ZIP builders per platform layout + `skills-lock`
  support; publish + marketing copy review (no fake metrics).
