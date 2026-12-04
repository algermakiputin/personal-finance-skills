"""JSON-in / JSON-out CLI for finance_core.

Usage:
    echo '<request>' | python3 -m finance_core
    python3 -m finance_core --help
    python3 -m finance_core --list-commands

Request: {"command": "<name>", ...command fields, "currency"?, "rounding"?}
Response: {"ok": true, "command": ..., "currency": ..., "result": ...,
           "assumptions": [...]}
Errors: {"ok": false, "command": ..., "error": "<code>", "message": ...}
Exit codes: 0 ok, 2 validation/currency error, 1 unexpected error.
"""

from __future__ import annotations

import argparse
import json
import sys

from . import budget, debt, ledger, providers
from .money import FinanceError, RoundingConfig


def _normalize_entries_cmd(payload):
    result = budget.normalize_entries(
        payload.get("entries", []),
        rounding=RoundingConfig.from_mapping(payload.get("rounding")),
    )
    return result["currency"], result, result.pop("assumptions")


COMMANDS = {
    "normalize": ("Normalize income/expense entries to monthly.", _normalize_entries_cmd),
    "cash_flow": ("Income minus expenses.", lambda p: _wrap(budget.cash_flow(p))),
    "savings_rate": ("Savings / income.", lambda p: _wrap(budget.savings_rate(p))),
    "dti": ("Debt-to-income ratio.", lambda p: _wrap(budget.debt_to_income(p))),
    "emergency_coverage": ("Emergency fund coverage in months.", lambda p: _wrap(budget.emergency_coverage(p))),
    "budget_allocation": ("Allocate pay by method.", lambda p: _wrap(budget.budget_allocation(p))),
    "safe_to_spend": ("Spendable remainder.", lambda p: _wrap(budget.safe_to_spend(p))),
    "savings_timeline": ("Months to reach a savings goal.", lambda p: _wrap(budget.savings_timeline(p))),
    "budget_envelopes": ("Named envelopes with rollover rules.", lambda p: _wrap(budget.budget_envelopes(p))),
    "affordability_true_cost": ("True cost vs safe-to-spend.", lambda p: _wrap(budget.affordability_true_cost(p))),
    "health_bundle": ("Ratio bundle with plain-language bands.", lambda p: _wrap(budget.health_bundle(p))),
    "household_split": ("Fair multi-member expense splits.", lambda p: _wrap(budget.household_split(p))),
    "goals_allocate": ("Allocate one pool across goals.", lambda p: _wrap(budget.goals_allocate(p))),
    "emergency_tiers": ("Tiered emergency targets + timelines.", lambda p: _wrap(budget.emergency_tiers(p))),
    "debt_simulate": ("Snowball/avalanche simulation.", lambda p: _wrap(debt.simulate(p))),
    "debt_compare": ("Compare snowball vs avalanche.", lambda p: _wrap(debt.compare_strategies(p))),
    "reset_plan": ("30-day minimums-first stabilization.", lambda p: _wrap(debt.reset_plan(p))),
}

for _name, _desc in sorted(ledger.LEDGER_COMMANDS.items()):
    COMMANDS[_name] = (_desc, (lambda n: (lambda p: ledger.execute(n, p)))(_name))
for _name, _desc in sorted(providers.PROVIDER_COMMANDS.items()):
    COMMANDS[_name] = (_desc, (lambda n: (lambda p: providers.execute_provider(n, p)))(_name))

INPUT_ERRORS = ("validation_error", "currency_mismatch", "non_amortizing",
                "stale_workspace", "corrupt_workspace",
                "confirmation_required", "unsupported_schema", "not_found")


def _wrap(result: dict):
    currency = result.pop("currency")
    assumptions = result.pop("assumptions")
    return currency, result, assumptions


def run_request(payload: dict) -> dict:
    if not isinstance(payload, dict):
        return {"ok": False, "command": None, "error": "validation_error",
                "message": "Request must be a JSON object."}
    command = payload.get("command")
    if command not in COMMANDS:
        return {"ok": False, "command": command, "error": "validation_error",
                "message": f"Unknown command {command!r}; expected one of {sorted(COMMANDS)}."}
    try:
        currency, result, assumptions = COMMANDS[command][1](payload)
    except FinanceError as exc:
        return {"ok": False, "command": command, "error": exc.code, "message": exc.message}
    return {"ok": True, "command": command, "currency": currency,
            "result": result, "assumptions": assumptions}


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(prog="finance_core", description=__doc__)
    parser.add_argument("--list-commands", action="store_true", help="List commands and exit.")
    args = parser.parse_args(argv)
    if args.list_commands:
        for name, (desc, _) in sorted(COMMANDS.items()):
            print(f"{name}: {desc}")
        return 0
    raw = sys.stdin.read()
    if not raw.strip():
        print(json.dumps({"ok": False, "command": None, "error": "validation_error",
                          "message": "Empty stdin; pass a JSON request."}))
        return 2
    try:
        payload = json.loads(raw)
    except json.JSONDecodeError as exc:
        print(json.dumps({"ok": False, "command": None, "error": "validation_error",
                          "message": f"Invalid JSON: {exc}."}))
        return 2
    response = run_request(payload)
    print(json.dumps(response, indent=2))
    if response.get("ok"):
        return 0
    if response.get("error") in INPUT_ERRORS:
        return 2
    return 1


if __name__ == "__main__":
    sys.exit(main())
