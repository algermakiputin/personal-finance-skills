# Personal Finance Skills

Free, open-source [Agent Skills](https://agentskills.io/specification.md)
for personal budgeting and debt payoff planning — with a deterministic
Python engine, so the numbers are computed, not guessed. Answer one-off
questions, keep a portable ledger you own, or optionally connect Hunter
Vault data — no account required for the first two.

Built by [Hunter Vault](https://huntervault.app). MIT licensed.

> Educational tooling only — not financial advice. Your figures stay on
> your machine: no network calls, no telemetry, no accounts. See
> [PRIVACY.md](PRIVACY.md) and [SECURITY.md](SECURITY.md).

## The two skills

| Skill | What it does |
| ----- | ------------ |
| [personal-finance-manager](skills/personal-finance-manager/SKILL.md) | Monthly budgets, income/expense normalization, cash flow, savings rate, DTI, emergency-fund coverage, budget allocation, safe-to-spend, savings timelines |
| [debt-payoff-planner](skills/debt-payoff-planner/SKILL.md) | Snowball vs avalanche simulation, monthly interest accrual, payoff schedules, strategy comparison, debt-free date |

Both skills bundle the same `finance_core` engine (vendored, standard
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

- `skills/` — the two skill packages (`SKILL.md` + scripts/references/assets)
- `packages/finance-core/` — the engine (stdlib only, JSON in/out, 34 commands)
- `templates/` — 8 CSV templates + field guides (budget, debt, savings, review)
- `prompts/` — ChatGPT / Claude prompt kits and install alternatives
- `examples/` — 14 worked conversations (synthetic data) + sample workspace + datasets + reports
- `evaluations/` — activation/understanding/honesty/privacy/persistence/connected scenarios + rubrics
- `docs/` — research, compatibility, architecture, methodology, data schema, MCP audit, install guides
- `tooling/` — validator, engine-vendoring build, reproducible packager
- `tests/` — 144 unit + packaging tests (`python3 -m unittest discover -s tests`)
- `dist/` — release ZIPs + `manifest.json` + `SHA256SUMS` (built, verified)

## Verify before you trust

```bash
python3 -m unittest discover -s tests          # 144 tests
python3 tooling/validation/validate.py --run-cli --strict
python3 tooling/build/vendor.py check-deps --root .
python3 tooling/packaging/package.py --version 1.1.0
```

Recorded results: [docs/release-verification.md](docs/release-verification.md).

## Contributing

Small, tested, Decimal-only changes welcome — see
[CONTRIBUTING.md](CONTRIBUTING.md). Never commit real financial data.
