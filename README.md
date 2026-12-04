# Personal Finance Skills

[![skills.sh](https://skills.sh/b/algermakiputin/personal-finance-skills)](https://skills.sh/algermakiputin/personal-finance-skills)

Free, open-source [Agent Skills](https://agentskills.io/specification.md)
for personal budgeting and debt payoff planning — with a deterministic
Python engine, so the numbers are computed, not guessed. Answer one-off
questions, keep a portable ledger you own, or optionally connect Hunter
Vault data — no account required for the first two.

Built by [Hunter Vault](https://huntervault.app). MIT licensed.

> Educational tooling only — not financial advice. Your figures stay on
> your machine: no network calls, no telemetry, no accounts. See
> [PRIVACY.md](PRIVACY.md) and [SECURITY.md](SECURITY.md).

## The skills

| Skill | What it does |
| ----- | ------------ |
| [personal-finance-guide](skills/personal-finance-guide/SKILL.md) | Single front door: classifies any money question and routes it to the right specialist of the 16 skills |
| [personal-finance-manager](skills/personal-finance-manager/SKILL.md) | Monthly budgets, income/expense normalization, cash flow, savings rate, DTI, emergency-fund coverage, budget allocation, safe-to-spend, savings timelines |
| [debt-payoff-planner](skills/debt-payoff-planner/SKILL.md) | Snowball vs avalanche simulation, monthly interest accrual, payoff schedules, strategy comparison, debt-free date |
| [budget-planner](skills/budget-planner/SKILL.md) | Named envelopes with rollover rules, 50/30/20, zero-based, pay-yourself-first, household bill splits |
| [expense-analyzer](skills/expense-analyzer/SKILL.md) | Month comparison with spike/drop flags, recurring-charge detection, annual rollups, net worth, offline spreadsheet parsing |
| [savings-planner](skills/savings-planner/SKILL.md) | Multi-goal allocation, savings timelines, emergency coverage, tiered 1/3/6-month targets |
| [safe-to-spend](skills/safe-to-spend/SKILL.md) | Bill-aware safe-to-spend, true-cost vs safe-to-spend verdicts, health-bundle bands |
| [household-finance](skills/household-finance/SKILL.md) | Equal/proportional/shares/custom bill splits, joint budgets, shared envelopes, per-member totals |
| [financial-health-check](skills/financial-health-check/SKILL.md) | Savings-rate, DTI, and emergency-coverage bands plus net-worth snapshots |
| [subscription-auditor](skills/subscription-auditor/SKILL.md) | Recurring-charge detection, annualized costs, renewal calendars, keep-or-cancel ranking |
| [financial-habit-coach](skills/financial-habit-coach/SKILL.md) | Review rhythm, spending deltas, streaks from history, one tiny next action |
| [gaming-hobby-finance](skills/gaming-hobby-finance/SKILL.md) | Fun-money envelopes, true-cost checks, save-up timelines for hobby buys |
| [financial-reset](skills/financial-reset/SKILL.md) | 30-day minimums-first triage, stable/tight/shortfall verdicts, buffer top-ups |
| [financial-year-review](skills/financial-year-review/SKILL.md) | Annual rollups, best/worst months, drift checks, review rhythm |
| [emergency-fund-planner](skills/emergency-fund-planner/SKILL.md) | 1/3/6-month tier targets, coverage in months, fill timelines |
| [purchase-affordability](skills/purchase-affordability/SKILL.md) | True-cost verdicts with shortfalls, save-up timelines for one buy |
| [net-worth-tracker](skills/net-worth-tracker/SKILL.md) | Dated snapshots, per-currency deltas, drift flags |

### Which skill?

Not sure? Install [personal-finance-guide](skills/personal-finance-guide/SKILL.md):
one upload that classifies any money question and guides you from the
right playbook. Or pick directly:

- **"Can I afford this?"** — [safe-to-spend](skills/safe-to-spend/SKILL.md)
  for the guilt-free remainder right now,
  [purchase-affordability](skills/purchase-affordability/SKILL.md) to
  judge one specific buy (and plan the save-up),
  [gaming-hobby-finance](skills/gaming-hobby-finance/SKILL.md) when
  it's fun money.
- **"Plan my spending"** — [budget-planner](skills/budget-planner/SKILL.md)
  for one person's envelopes,
  [household-finance](skills/household-finance/SKILL.md) for shared
  costs across people,
  [personal-finance-manager](skills/personal-finance-manager/SKILL.md)
  for mixed money questions.
- **"Where did it go?"** — [expense-analyzer](skills/expense-analyzer/SKILL.md)
  for month reviews,
  [subscription-auditor](skills/subscription-auditor/SKILL.md) for
  recurring charges,
  [financial-year-review](skills/financial-year-review/SKILL.md) for
  the whole year.
- **"Grow my savings"** — [savings-planner](skills/savings-planner/SKILL.md)
  for named goals,
  [emergency-fund-planner](skills/emergency-fund-planner/SKILL.md)
  for the safety-net tiers.
- **"Handle my debt"** — [financial-reset](skills/financial-reset/SKILL.md)
  to cover this month's minimums first,
  [debt-payoff-planner](skills/debt-payoff-planner/SKILL.md) for the
  payoff strategy.
- **"How am I doing?"** — [financial-health-check](skills/financial-health-check/SKILL.md)
  for a one-time checkup,
  [net-worth-tracker](skills/net-worth-tracker/SKILL.md) for the
  wealth trend,
  [financial-habit-coach](skills/financial-habit-coach/SKILL.md) for
  the review routine.

All seventeen skills bundle the same `finance_core` engine (vendored, standard
library only, `Decimal` arithmetic) and work wherever Agent Skills run:
Claude Code, Codex, Cursor, Copilot, claude.ai, ChatGPT, and both
Skills APIs. Per-platform steps live in [docs/installation/](docs/installation/README.md).

Three ways to work: **stateless** (facts in chat, nothing saved),
**portable ledger** (a `my-finances/` workspace of JSON/CSV files you
own — record, reconcile, import statements, monthly reports), and
**connected** (optional Hunter Vault MCP link for your synced data;
read-first, consent-gated, see
[docs/installation/mcp-connect.md](docs/installation/mcp-connect.md)).

No Skills support where you chat? Use the manual
[prompt kits](prompts/chatgpt/install.md) (copy-paste / Custom GPT) —
every figure there is labeled an ESTIMATE unless code execution runs
the bundled scripts.

## Quick start

The engine runs anywhere Python 3.9+ does:

```bash
echo '{"command":"cash_flow","income":[{"label":"pay","amount":"5000"}],
  "expenses":[{"label":"rent","amount":"1800"}],"currency":"USD"}' \
  | python3 -m finance_core
```

Install a skill with the [skills CLI](docs/installation/skills-cli.md):

```bash
npx skills add <this-repo-url> --skill personal-finance-manager
npx skills add <this-repo-url> --skill debt-payoff-planner
npx skills add <this-repo-url> --skill budget-planner
npx skills add <this-repo-url> --skill expense-analyzer
npx skills add <this-repo-url> --skill savings-planner
npx skills add <this-repo-url> --skill safe-to-spend
npx skills add <this-repo-url> --skill household-finance
npx skills add <this-repo-url> --skill financial-health-check
npx skills add <this-repo-url> --skill subscription-auditor
npx skills add <this-repo-url> --skill financial-habit-coach
npx skills add <this-repo-url> --skill gaming-hobby-finance
npx skills add <this-repo-url> --skill financial-reset
npx skills add <this-repo-url> --skill financial-year-review
npx skills add <this-repo-url> --skill emergency-fund-planner
npx skills add <this-repo-url> --skill purchase-affordability
npx skills add <this-repo-url> --skill net-worth-tracker
npx skills add <this-repo-url> --skill personal-finance-guide
```

Or download the verified ZIPs from the
[latest release](https://github.com/algermakiputin/personal-finance-skills/releases/latest)
and check them:

```bash
cd dist && sha256sum -c SHA256SUMS
```

## Why deterministic math?

LLMs are fluent but sloppy with arithmetic — a wrong interest total
looks exactly like a right one. Here every number flows through
`finance_core`: fixed formulas, `Decimal` precision, declared
assumptions, honest failure states (a payment below monthly interest
returns `non_amortizing` instead of inventing a payoff date). The model
explains; the engine computes.

## What's inside

- `skills/` — the sixteen skill packages (`SKILL.md` + scripts/references/assets)
- `packages/finance-core/` — the engine (stdlib only, JSON in/out, 48 commands)
- `templates/` — 22 CSV templates + field guides (budget, debt, savings, review, + 14 skills)
- `prompts/` — ChatGPT / Claude prompt kits and install alternatives
- `examples/` — 42 worked conversations (synthetic data) + sample workspace + datasets + reports
- `evaluations/` — activation matrix + per-skill scenarios (activation, traps, no-exec fallback) + rubrics
- `docs/` — research, compatibility, architecture, methodology, data schema, MCP audit, install guides
- `tooling/` — validator, engine-vendoring build, reproducible packager
- `tests/` — 280 unit + packaging tests (`python3 -m unittest discover -s tests`)
- `dist/` — release ZIPs + `manifest.json` + `SHA256SUMS` (built, verified)

## Verify before you trust

```bash
python3 -m unittest discover -s tests          # 280 tests
python3 tooling/validation/validate.py --run-cli --strict
python3 tooling/build/vendor.py check-deps --root .
python3 tooling/packaging/package.py --version 1.2.0
```

Recorded results: [docs/release-verification.md](docs/release-verification.md).

## Contributing

Small, tested, Decimal-only changes welcome — see
[CONTRIBUTING.md](CONTRIBUTING.md). Never commit real financial data.
