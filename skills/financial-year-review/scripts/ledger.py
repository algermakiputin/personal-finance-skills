#!/usr/bin/env python3
"""Ledger + provider CLI: portable workspaces and record normalization.

Self-contained: uses the vendored ``finance_core`` package in this directory.
Standard library only. No network access.

Two modes (see references/ledger-guide.md):

* Inline: pass {"workspace": {...}} on stdin; the updated workspace comes
  back in the response. Nothing is written anywhere.
* File mode: pass {"workspace_dir": "<dir>"}; the workspace is loaded,
  validated, operated on, and saved atomically with a backup. Works only
  where the host grants filesystem access. Only the allowlisted workspace
  files are ever touched, and never outside the given directory.

Usage:
    python3 scripts/ledger.py <command> < request.json
    python3 scripts/ledger.py --help
    python3 scripts/ledger.py --list-commands

Request: JSON object with command fields; amounts are decimal strings
    (never floats). Response: {"ok": true, ...} or {"ok": false, ...}.
Exit codes: 0 ok, 2 input/validation error, 1 unexpected error.
Limits: stdin capped at 1 MiB; stdout truncated at 30_000 chars (use file
    mode for large workspaces).
"""

import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from finance_core.__main__ import COMMANDS, run_request  # noqa: E402

ALLOWED = {
    "ledger_init",
    "ledger_validate",
    "ledger_balances",
    "ledger_reconcile",
    "ledger_duplicates",
    "ledger_report",
    "ledger_export",
    "ledger_add_account",
    "ledger_add_category",
    "ledger_add_income",
    "ledger_add_expense",
    "ledger_add_transfer",
    "ledger_update",
    "ledger_delete",
    "ledger_budget",
    "ledger_debt_payment",
    "ledger_goal",
    "ledger_import",
    "ledger_commit",
    "ledger_migrate",
    "mcp_normalize",
    "mcp_conversation",
    "mcp_scope",
    "mcp_freshness",
}

MAX_STDIN_BYTES = 1024 * 1024
MAX_STDOUT_CHARS = 30000


def _fail(message, code="validation_error"):
    print(json.dumps({"ok": False, "error": code, "message": message}))
    return 2


def main(argv):
    if len(argv) == 2 and argv[1] in ("--help", "-h"):
        print(__doc__)
        return 0
    if len(argv) == 2 and argv[1] == "--list-commands":
        for name in sorted(ALLOWED):
            print("%s: %s" % (name, COMMANDS[name][0]))
        return 0
    if len(argv) != 2 or argv[1] not in ALLOWED:
        print(
            "Usage: %s <%s> < request.json" % (argv[0], "|".join(sorted(ALLOWED))),
            file=sys.stderr,
        )
        return 2
    raw = sys.stdin.read(MAX_STDIN_BYTES + 1)
    if len(raw) > MAX_STDIN_BYTES:
        return _fail("Request exceeds 1 MiB stdin limit.")
    try:
        payload = json.loads(raw or "{}")
    except json.JSONDecodeError as exc:
        return _fail("Invalid JSON: %s." % exc)
    if not isinstance(payload, dict):
        return _fail("Request must be a JSON object.")
    payload["command"] = argv[1]
    try:
        response = run_request(payload)
    except Exception as exc:  # noqa: BLE001 - never leak a traceback as math
        return _fail("Internal error: %s." % exc, code="internal_error")
    print(json.dumps(response, indent=2)[:MAX_STDOUT_CHARS])
    if response.get("ok"):
        return 0
    if response.get("error") in (
        "validation_error", "currency_mismatch", "non_amortizing",
        "stale_workspace", "corrupt_workspace", "confirmation_required",
        "unsupported_schema", "not_found",
    ):
        return 2
    return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
