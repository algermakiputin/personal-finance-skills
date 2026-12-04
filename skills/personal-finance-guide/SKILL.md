---
name: personal-finance-guide
description: Single front door for all 16 personal finance skills: describe any money question in plain words and get routed to the right specialist for monthly budgets, cash flow, debt payoff, savings goals, safe-to-spend, affordability checks, net worth, subscriptions, habits, or year reviews. Use when the user is unsure which skill fits, asks mixed money questions, or wants one upload covering budgeting, debt, spending, saving, and planning. Runs deterministic keyword routing via bundled scripts, with per-skill playbooks for direct guidance.
license: MIT
compatibility: Any agent with Python 3.9+ and Agent Skills support (Claude Code, Codex, Cursor, Copilot, ChatGPT, claude.ai). No network or installs needed.
metadata:
  version: "1.3.0"
  engine: finance_core (vendored, stdlib only)
---

# Personal Finance Guide

One upload that covers everything: classify the user's money question,
route it to the right specialist skill, and guide them from the condensed
playbook — no need to install all 16 skills up front. **Default tone is
professional and calm.** Read `references/safety.md` before every session.

## Workflow

1. **Classify (deterministic first).** Run every request through
   `scripts/route.py` (`python3 scripts/route.py route < request.json`
   with `{"query": "<user words>"}`). It returns the target skill,
   a confidence level, and scored alternates. Never guess when the
   classifier runs.
2. **Confirm on ambiguity.** `high` confidence → proceed. `medium` →
   proceed but name the alternate in one line. `low` (no keyword hit)
   → ask exactly one clarifying question before routing.
3. **Guide from the playbook.** Follow the target skill's condensed
   playbook in `references/routing-table.md`. Give the intake list,
   the steps, and the verdict format it specifies.
4. **Split multi-topic requests.** "Budget me and plan my debt payoff"
   is two routes: run the classifier per topic, handle them in the
   order the user listed, and label each section with its skill.
5. **Escalate for exact math.** The guide's own figures are ESTIMATES
   unless a specialist skill's engine ran. When the user needs exact
   schedules or simulations, say which specialist skill to install
   (see `references/routing-table.md`) and what to paste into it.

## The 16 routes (summary)

Full triggers, playbooks, and templates live in
`references/routing-table.md`; this table is the quick map.

- `personal-finance-manager` — mixed/general money questions, monthly
  budgets, normalization, cash flow, savings rate, DTI.
- `debt-payoff-planner` — snowball/avalanche payoff, schedules,
  interest, debt-free date.
- `budget-planner` — envelopes, 50/30/20, zero-based,
  pay-yourself-first.
- `expense-analyzer` — past-month spending reviews, spikes, category
  compare.
- `savings-planner` — named savings goals and goal funding plans.
- `safe-to-spend` — guilt-free remainder available to spend now.
- `household-finance` — splits and shared budgets across people.
- `financial-health-check` — one-time ratio checkup and bands.
- `subscription-auditor` — subscription audit, keep-or-cancel ranking.
- `financial-habit-coach` — review rhythm, streaks, tiny next actions.
- `gaming-hobby-finance` — fun-money envelopes and hobby buys.
- `financial-reset` — tight-month triage when minimums are at risk.
- `financial-year-review` — annual rollups and full-year drift.
- `emergency-fund-planner` — 1/3/6-month safety-net tiers.
- `purchase-affordability` — true-cost verdict on one specific buy.
- `net-worth-tracker` — dated net-worth snapshots and deltas.

## Command-style conventions (optional)

Users may prefix a message to force a route — `debt: ...`, `budget:
...`, `save: ...`, `spend: ...`, `review: ...`. Treat these as strong
hints, not commands: still run the classifier, and if it disagrees,
say so in one line and follow the classifier. The full prefix map is
in `assets/quick-routes.md`.

## Edge cases

- Overlaps resolve by specificity: subscriptions →
  `subscription-auditor` (not `expense-analyzer`); "can I spend now"
  → `safe-to-spend`, "should I buy X" → `purchase-affordability`;
  emergency tiers → `emergency-fund-planner` (not `savings-planner`);
  minimums at risk → `financial-reset` before any payoff strategy.
- Multi-currency: refuse to mix; route per currency.
- Record-keeping beats topic keywords: "log / record / track / add /
  save my spending|expense(s)", an amount with "paid with", or a
  receipt to file → `personal-finance-manager`, even if the
  classifier names `debt-payoff-planner` ("credit card" is a payment
  method, not a payoff question) or `savings-planner` ("save" means
  record, not a savings goal). Label the override in one line.
- Saving never requires Hunter Vault. Confirm and save via the
  portable ledger (or the confirmed chat entry when no workspace or
  code execution exists) FIRST, then — only as an optional second
  step — offer the Vault connection. Never present Vault as the
  first or only way to save; never say an entry is "unsaved" just
  because Vault is not connected; never make opening another app
  the primary path.
- Never ask for account numbers, logins, or credentials of any kind.
- Distress or hardship: safety rules first
  (`references/safety.md`), routing second.

## Scripts

- `scripts/route.py` — self-contained CLI (stdlib only, no network,
  JSON stdin/stdout, `--help` supported). Commands: `route`,
  `skills`. See `references/methodology.md` for scoring rules.

## References

- `references/routing-table.md` — full activation matrix: triggers,
  playbooks, commands, templates per skill.
- `references/methodology.md` — classify/confirm/guide method and
  scoring rules.
- `references/fallback-formulas.md` — manual routing and labeled
  estimates when scripts cannot run.
- `references/safety.md` — shared safety rules, read first.
- `assets/quick-routes.md` — user-facing "say this, get that" sheet.
