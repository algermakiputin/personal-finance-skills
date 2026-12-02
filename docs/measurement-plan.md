# Measurement Plan

What we measure on the website — and what we deliberately don't.

## Principles

- **Downloads != installs != users.** A ZIP fetch means a file moved;
  it says nothing about installation, activation, or value. Report
  each stage separately and never conflate them.
- **No sensitive data, ever.** No amounts, balances, APRs, currencies
  from user sessions, no file names of uploads, no prompt contents, no
  identifiers that could reconstruct someone's finances. Analytics sees
  page and button events only.
- **No in-skill telemetry.** The skills and engine contain zero
  analytics calls (enforced by `test_no_telemetry_in_code`). This plan
  covers the marketing site only.

## GA4 events

| Event | Trigger | Parameters |
| ----- | ------- | ---------- |
| `skill_page_viewed` | View of `/skills/*` | `skill_name`, `page_path`, `referrer_host` |
| `install_tab_selected` | Click on a platform install tab | `skill_name`, `platform` |
| `skill_download_started` | Click a ZIP download link | `skill_name`, `file_name`, `file_size_bytes`, `manifest_version` |
| `kit_download_started` | Click a prompt-kit link | `kit_name`, `file_name`, `manifest_version` |
| `template_download_started` | Click a template/CSV link | `template_name` |
| `copy_install_command` | Click a copy button on a command | `skill_name`, `platform` |
| `manifest_fetched` | Build-time manifest validation (server-side) | `manifest_version`, `ok` |
| `faq_expanded` | FAQ accordion open | `skill_name`, `question_id` |
| `outbound_github` | Click through to the repo | `skill_name`, `destination` |

Standard `page_view`, `session_start`, and `first_visit` remain enabled.
No custom dimensions carry free text from users.

## Funnel (per skill)

1. `skill_page_viewed` → 2. `install_tab_selected` or
   `skill_download_started` → 3. return visit within 30 days (retention
   proxy). Step 3 is the only success metric we optimize; step 2 is
   diagnostic. There is no step 4 — we cannot and will not observe
   in-agent usage.

## Reporting rules

- Report downloads and installs-tab selections as separate numbers with
  the label "downloads are not installs".
- Never publish per-user, per-cohort-finance, or cross-site-journey
  breakdowns.
- Quarterly review: drop any event nobody used for a decision.
- Respect Do-Not-Track and consent-mode denials: when consent is
  denied, no GA4 tag fires at all (no "anonymous ping" fallback).
