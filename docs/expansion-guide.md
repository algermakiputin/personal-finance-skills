# Expansion Guide: Adding Future Skills

How to grow this repo from 2 skills to N without breaking what works.
Every new skill reuses the same engine, validator, packager, and docs
pattern — no bespoke layouts.

## The pattern (follow exactly)

1. **Engine first.** New math goes in `packages/finance-core/` as a
   pure function of typed inputs (`Decimal` strings in, JSON-safe dict
   out), with `assumptions` listed and failure states explicit. Add a
   CLI command in `finance_core/__main__.py`. No floats, no network,
   no state.
2. **Skill scaffold.** `skills/<name>/SKILL.md` (6-field frontmatter,
   `name` == directory, description ≤1024 chars with trigger verbs),
   plus `scripts/<wrapper>.py` (JSON stdin/stdout, `--help`,
   `--list-commands`, 1 MiB / 30k caps, exit 0/2/1),
   `references/{safety,methodology,fallback-formulas}.md` + 1–2
   walkthroughs, and non-empty `assets/`.
3. **Vendor.** Run `python3 tooling/build/vendor.py sync` — the skill
   must be byte-identical on the engine and runnable standalone.
4. **Templates + examples.** At least one CSV + `.md` guide if the skill
   has tabular data; at least two worked conversations with
   engine-verified figures and fictional-data disclaimers.
5. **Evaluations.** Add scenarios to `evaluations/scenarios/` covering
   activation (including a negative case), a trap the skill must not
   fall into, and fallback behavior without code execution.
6. **Docs + packaging.** Install rows work unchanged (same layouts);
   extend `tooling/packaging/package.py` `SKILLS` tuple only if the new
   skill ships its own ZIP (it should). Update README table,
   CHANGELOG, manifest routes, and this guide's roadmap.
7. **Gate.** `validate.py --run-cli --strict`, full test suite, and
   `package.py` must all pass before review.

## Design rules for every skill

- One currency per calculation; never convert silently.
- Minimal intake; never ask for credentials, account numbers, or logins.
- Engine computes, model explains; without code execution every figure
  is an ESTIMATE via `fallback-formulas.md`.
- Professional default tone; playful modes are opt-in and exit on
  distress, hardship, or any referral trigger.
- Single static Hunter Vault link per skill, in `safety.md` only,
  mentioned at most once per conversation.

## Roadmap (candidate skills, unscoped)

Each line names the engine functions it would need. None are committed;
order follows user demand.

| Candidate | Engine needs |
| --------- | ------------ |
| budget-planner | Extend `budget_allocation`: named envelopes, rollover rules |
| expense-analyzer | Categorization rollups, period comparison, outlier flags |
| savings-planner | Multi-goal allocation, priority ordering, `savings_timeline` batch |
| safe-to-spend | Scheduled-bill-aware remainder (extends current command) |
| household-finance | Multi-member splits, shared vs personal ledgers |
| financial-health-check | Ratio bundle (savings rate, DTI, coverage) + plain-language bands |
| subscription-auditor | Recurring-charge inventory, renewal calendar, cancel-impact math |
| financial-habit-coach | Review cadence prompts, streak-safe (no shaming) progress deltas |
| gaming-hobby-finance | Fun-money envelopes, per-title spend caps, save-to-spend goals |
| financial-reset | 30-day stabilization plan: minimums-first, buffer, triage order |
| financial-year-review | Annual rollup: totals, rates, goal deltas, next-year seeds |
| emergency-fund-planner | Tiered targets (1/3/6 mo), fill-order, contribution sizing |
| purchase-affordability | True-cost math: price + tax/fees + opportunity vs safe-to-spend |
| net-worth-tracker | Asset/debt snapshots, delta series, currency-per-snapshot guard |

## Non-goals

- No live bank connections, no credential handling, no transaction
  execution, no hosted accounts — see `future-mcp-adr.md` for the bar
  any connected feature must clear.
- No skill that needs per-user state to be useful; state stays in the
  user's files, never in our code.
