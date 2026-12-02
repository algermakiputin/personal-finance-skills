# Architecture

## Principle

The LLM plans and explains; `finance_core` computes. All money math runs
in deterministic Decimal code so results are reproducible and testable.

## Components

```text
skills/personal-finance-manager/   SKILL.md + scripts/ (budget + ledger CLIs)
skills/debt-payoff-planner/        SKILL.md + scripts/ (debt + ledger CLIs)
packages/finance-core/finance_core/
  __init__.py    public API + __all__
  money.py       Decimal parsing, rounding config, currency guard, errors
  budget.py      normalization, cash flow, savings rate, DTI, emergency
                 coverage, allocation, safe-to-spend, savings timeline
  debt.py        interest accrual, snowball/avalanche sim, schedules,
                 strategy comparison
  ledger.py      portable workspaces (schema v1): CRUD, transfers, debt
                 payments, budgets, goals, reconcile, duplicates, reports,
                 CSV import + review, export, migration, atomic file IO
  providers.py   common record shape: conversation validation, MCP tool
                 parsing (pinned formats), scope + freshness checks
  __main__.py    JSON-in / JSON-out CLI (one command per request)
tests/           unittest suite (stdlib only)
```

## Modes (v1.1.0)

Stateless (facts in chat, nothing saved), portable ledger (user-owned
`my-finances/` workspaces, inline or atomic file mode — see
`docs/data-schema.md`), and connected (optional Hunter Vault MCP
provider — see `docs/connected-finance-architecture.md`). Calculators
never touch the network; skill scripts never open MCP connections; the
host owns authorized connections and file writes outside workspaces.

## Data flow

1. Agent collects user figures (or reads a CSV) into a JSON request.
2. Agent invokes `python3 -m finance_core` with the JSON on stdin
   (non-interactive, `--help` supported, distinct exit codes).
3. Engine validates input, computes with `Decimal`, returns stable-schema
   JSON on stdout; diagnostics go to stderr.
4. Agent renders the explanation from engine output — never recomputes.

## Invariants

- `Decimal` everywhere; float input rejected (pass amounts as strings).
- No silent FX: mixed currencies raise `CurrencyMismatchError`; every
  multi-money call takes one declared currency or consistent per-item
  currency fields.
- Rounding is explicit: `ROUND_HALF_UP` to cents by default,
  configurable per call; interest rounded per period (documented in
  financial-methodology.md).
- Stable schemas: response objects always include `ok`, `command`,
  `currency`, `result`, `assumptions`; errors return `ok: false` +
  machine-readable `error` code.
- Stdlib only: `decimal`, `json`, `argparse`, `unittest`, `dataclasses`.

## Security boundaries

- Engine is offline: no sockets, no subprocesses, no file writes except
  stdout. Bank exports are parsed as data, never executed.
- CSV-facing helpers neutralize formula-injection prefixes.
- Skill scripts are thin wrappers that exec the engine with capped
  output; they add no credentials, network, or state changes.
