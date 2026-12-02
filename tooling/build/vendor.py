#!/usr/bin/env python3
"""Vendor finance_core into each skill so skills run standalone.

Usage:
    python3 tooling/build/vendor.py check [--root DIR]
    python3 tooling/build/vendor.py sync [--root DIR]
    python3 tooling/build/vendor.py check-deps [--root DIR]

- check: fail if any vendored copy drifts from packages/finance-core.
- sync: copy package modules into each skills/*/scripts/finance_core.
- check-deps: fail on non-stdlib or network imports (AST-based).

Stdlib only. Each skill must work with no installs and no network.
"""

from __future__ import annotations

import argparse
import ast
import shutil
import sys
from pathlib import Path

ENGINE_MODULES = ("__init__.py", "__main__.py", "budget.py", "debt.py",
                  "money.py", "ledger.py", "providers.py")
NETWORK_ROOTS = {
    "socket", "urllib", "requests", "httpx", "aiohttp", "http", "ssl",
    "ftplib", "telnetlib", "smtplib", "websocket", "websockets",
}


def _repo_root(root):
    return Path(root)


def _skills(root):
    skills_dir = root / "skills"
    if not skills_dir.is_dir():
        return []
    return sorted(p for p in skills_dir.iterdir()
                  if p.is_dir() and (p / "SKILL.md").is_file())


def _stdlib_names():
    names = getattr(sys, "stdlib_module_names", None)
    if names:
        return set(names)
    return {
        "argparse", "ast", "base64", "cmath", "collections", "copy", "csv",
        "dataclasses", "datetime", "decimal", "difflib", "enum", "functools",
        "hashlib", "hmac", "io", "itertools", "json", "logging", "math",
        "operator", "os", "pathlib", "re", "shutil", "statistics", "string",
        "subprocess", "sys", "tempfile", "textwrap", "typing", "unittest",
        "uuid", "zipfile",
    }


def check(root):
    root = _repo_root(root)
    package = root / "packages" / "finance-core" / "finance_core"
    failures = []
    for skill in _skills(root):
        vendored = skill / "scripts" / "finance_core"
        for module in ENGINE_MODULES:
            src, dst = package / module, vendored / module
            if not dst.is_file():
                failures.append("%s: missing %s" % (skill.name, module))
            elif not src.is_file():
                failures.append("package: missing %s" % module)
            elif src.read_bytes() != dst.read_bytes():
                failures.append("%s: %s drifts from package" % (skill.name, module))
    for failure in failures:
        print("MISMATCH: %s" % failure)
    if failures:
        print("FAIL: %d vendored mismatch(es). Run 'vendor.py sync'." % len(failures))
        return 1
    print("PASS: all vendored copies match packages/finance-core.")
    return 0


def sync(root):
    root = _repo_root(root)
    package = root / "packages" / "finance-core" / "finance_core"
    for module in ENGINE_MODULES:
        if not (package / module).is_file():
            print("FAIL: package module missing: %s" % module)
            return 1
    for skill in _skills(root):
        vendored = skill / "scripts" / "finance_core"
        vendored.mkdir(parents=True, exist_ok=True)
        for module in ENGINE_MODULES:
            shutil.copyfile(package / module, vendored / module)
        print("synced %s (%d modules)" % (skill.name, len(ENGINE_MODULES)))
    return check(root)


def check_deps(root):
    root = _repo_root(root)
    stdlib = _stdlib_names()
    failures = []
    scanned = 0
    for base in [root / "packages" / "finance-core" / "finance_core"] + [
            s / "scripts" for s in _skills(root)]:
        if not base.is_dir():
            continue
        for path in sorted(base.rglob("*.py")):
            scanned += 1
            tree = ast.parse(path.read_text(encoding="utf-8"))
            for node in ast.walk(tree):
                names = []
                if isinstance(node, ast.Import):
                    names = [a.name.split(".")[0] for a in node.names]
                elif isinstance(node, ast.ImportFrom) and node.module:
                    if node.level:
                        continue  # relative: intra-package
                    names = [node.module.split(".")[0]]
                for name in names:
                    if name in ("finance_core", "__future__"):
                        continue
                    if name in NETWORK_ROOTS:
                        failures.append("%s: network import %s" % (path, name))
                    elif name not in stdlib:
                        failures.append("%s: external import %s" % (path, name))
    for failure in failures:
        print("FAIL: %s" % failure)
    if failures:
        return 1
    print("PASS: %d file(s) use stdlib imports only, no network modules." % scanned)
    return 0


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=("check", "sync", "check-deps"))
    parser.add_argument("--root", default=".")
    args = parser.parse_args(argv)
    if args.command == "check":
        return check(args.root)
    if args.command == "sync":
        return sync(args.root)
    return check_deps(args.root)


if __name__ == "__main__":
    sys.exit(main())
