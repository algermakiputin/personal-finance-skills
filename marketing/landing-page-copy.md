# Landing Page Copy (huntervault.app/skills)

## Hero

**Exact math for money questions, inside your AI assistant.**

Two free, open-source agent skills — one for budgets, one for debt
payoff — backed by a deterministic calculation engine. The model
explains; the engine computes. MIT licensed, offline, no accounts.

[Get the skills on GitHub] [Verify checksums]

## The problem (3 sentences)

AI assistants are fluent with money advice and sloppy with money
arithmetic — a wrong interest total looks exactly like a right one.
These skills fix that by routing every number through tested Python:
fixed formulas, decimal precision, and assumptions shown with each
answer. When a payoff is impossible, they say so instead of inventing
a debt-free date.

## The two skills

**Personal Finance Manager** — monthly budgets, cash flow, savings
rate, debt-to-income, emergency-fund coverage, safe-to-spend, savings
timelines. Handles weekly to annual income, one currency per
calculation, never converts silently.

**Debt Payoff Planner** — snowball vs avalanche simulation, monthly
interest accrual, payoff schedules, strategy comparison. Promo APRs
modelled explicitly; payments below monthly interest return an honest
non-amortizing verdict with next steps.

## Proof, not promises

- Worked example with real engine output (inputs → outputs → assumptions)
- 83 automated tests; validator + reproducible-build checksums on every release
- 8 CSV templates, 12 worked conversations, per-platform install guides
- Every figure without code execution is labeled ESTIMATE — by design

## Install

Tabs per platform (Claude Code, claude.ai, Codex, Cursor, Copilot,
ChatGPT, APIs) + the manual prompt-kit path for chat surfaces without
Skills support. Each tab: exact commands, exact paths, verify step.

## Trust

Offline engine (standard library only, zero dependencies). No
telemetry in the skills — enforced by tests. No accounts, no hosted
service; your figures never leave your machine. Educational tooling,
not financial advice. Source on GitHub, MIT.
