#!/usr/bin/env python3
"""Expense Analyzer CLI: deterministic spending analysis over JSON stdin.

Self-contained: uses the vendored ``finance_core`` package in this directory.
Standard library only. No network access, no file reads/writes besides
stdin/stdout/stderr.

Usage:
    python3 scripts/analyzer.py <command> < request.json
    python3 scripts/analyzer.py --help
    python3 scripts/analyzer.py --list-commands

Commands: normalize, cash_flow, health_bundle, period_compare,
    recurring_detect, review_cadence, annual_rollup, net_worth,
    spreadsheet_parse, spreadsheet_bundle.

Request: JSON object with command fields; amounts are decimal strings
    (never floats). Response: {"ok": true, "result": ..., "assumptions": [...]}
    or {"ok": false, "error": "<code>", "message": ...}.

Exit codes: 0 ok, 2 input/validation error, 1 unexpected error.
Limits: stdin capped at 1 MiB; stdout truncated at 30_000 chars.
"""

import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from finance_core.__main__ import COMMANDS, run_request  # noqa: E402

ALLOWED = {
    "normalize",
    "cash_flow",
    "health_bundle",
    "period_compare",
    "recurring_detect",
    "review_cadence",
    "annual_rollup",
    "net_worth",
    "spreadsheet_parse",
    "spreadsheet_bundle",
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
    return 0 if response.get("ok") else 2


if __name__ == "__main__":
    sys.exit(main(sys.argv))
