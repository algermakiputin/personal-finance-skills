#!/usr/bin/env python3
"""Skill validator: frontmatter, structure, refs, scripts, CSVs, secrets, sizes.

Usage:
    python3 tooling/validation/validate.py [--root DIR] [--json] [--strict]
    python3 tooling/validation/validate.py --run-cli   # also exercises --help

Checks (stdlib only, no third-party deps):
  1. Frontmatter: 6-field allowlist, name shape + name==dir, description
     1-1024 chars with no XML tags, no reserved words, compatibility<=500,
     metadata.version semver present.
  2. Structure: SKILL.md + scripts/ + references/ + assets/ layout, required
     reference files, non-empty assets, SKILL.md <500 lines.
  3. Refs: relative file mentions resolve inside the skill root (no absolute
     paths, no '..' escapes, one level deep: scripts|references|assets).
  4. Scripts: stdlib-only imports (AST), no network modules, no eval/exec/
     __import__, vendored finance_core byte-identical to the package.
  5. CSV safety: no formula-injection cell starts; every CSV has an .md doc.
  6. Secrets: high-confidence token/key patterns rejected.
  7. Size limits: single file <=25MB, skill dir <30MB uncompressed,
     files per skill <500 (Anthropic/OpenAI upload caps).

Exit codes: 0 pass, 1 failure. Warnings fail only with --strict.
"""

from __future__ import annotations

import argparse
import ast
import csv
import json
import re
import subprocess
import sys
from pathlib import Path

ALLOWED_FRONTMATTER = {
    "name", "description", "license", "compatibility", "metadata",
    "allowed-tools",
}
NAME_RE = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
SEMVER_RE = re.compile(r"^\d+\.\d+\.\d+([-.+][0-9A-Za-z.-]+)?$")
# Every skill ships these three references; per-skill extras add the
# walkthroughs and guides that make each skill complete.
DEFAULT_REQUIRED_REFS = [
    "safety.md", "methodology.md", "fallback-formulas.md",
]
EXTRA_REQUIRED_REFS = {
    "personal-finance-manager": [
        "budget-walkthrough.md", "frequencies.md",
    ],
    "debt-payoff-planner": [
        "debt-walkthrough.md", "strategy-guide.md",
    ],
    "budget-planner": [
        "envelope-walkthrough.md", "ledger-guide.md", "connected-mode.md",
    ],
    "expense-analyzer": [
        "review-walkthrough.md", "ledger-guide.md", "connected-mode.md",
    ],
    "savings-planner": [
        "goals-walkthrough.md", "ledger-guide.md", "connected-mode.md",
    ],
    "safe-to-spend": [
        "spend-walkthrough.md", "ledger-guide.md", "connected-mode.md",
    ],
    "household-finance": [
        "split-walkthrough.md", "ledger-guide.md", "connected-mode.md",
    ],
    "financial-health-check": [
        "checkup-walkthrough.md", "ledger-guide.md", "connected-mode.md",
    ],
    "subscription-auditor": [
        "audit-walkthrough.md", "ledger-guide.md", "connected-mode.md",
    ],
    "financial-habit-coach": [
        "habits-walkthrough.md", "ledger-guide.md", "connected-mode.md",
    ],
    "gaming-hobby-finance": [
        "hobby-walkthrough.md", "ledger-guide.md", "connected-mode.md",
    ],
    "financial-reset": [
        "reset-walkthrough.md", "ledger-guide.md", "connected-mode.md",
    ],
    "financial-year-review": [
        "year-walkthrough.md", "ledger-guide.md", "connected-mode.md",
    ],
    "emergency-fund-planner": [
        "emergency-walkthrough.md", "ledger-guide.md", "connected-mode.md",
    ],
    "purchase-affordability": [
        "purchase-walkthrough.md", "ledger-guide.md", "connected-mode.md",
    ],
    "net-worth-tracker": [
        "networth-walkthrough.md", "ledger-guide.md", "connected-mode.md",
    ],
    "personal-finance-router": [
        "routing-table.md",
    ],
}
REQUIRED_REFS = {
    skill: list(DEFAULT_REQUIRED_REFS) + extras
    for skill, extras in EXTRA_REQUIRED_REFS.items()
}
SKILL_WRAPPERS = {
    "personal-finance-manager": "budget.py",
    "debt-payoff-planner": "debt.py",
    "budget-planner": "planner.py",
    "expense-analyzer": "analyzer.py",
    "savings-planner": "savings.py",
    "safe-to-spend": "spend.py",
    "household-finance": "household.py",
    "financial-health-check": "health.py",
    "subscription-auditor": "subscriptions.py",
    "financial-habit-coach": "habits.py",
    "gaming-hobby-finance": "hobby.py",
    "financial-reset": "reset.py",
    "financial-year-review": "yearly.py",
    "emergency-fund-planner": "emergency.py",
    "purchase-affordability": "purchase.py",
    "net-worth-tracker": "networth.py",
    "personal-finance-router": "route.py",
}
# Must match tooling/build/vendor.py ENGINE_MODULES exactly (order too);
# tests/test_tooling.py asserts the equality so the two never drift apart.
ENGINE_MODULES = ("__init__.py", "__main__.py", "budget.py", "debt.py",
                  "money.py", "ledger.py", "providers.py")
NETWORK_MODULES = {
    "socket", "urllib", "urllib.request", "urllib.parse", "http",
    "http.client", "http.server", "requests", "httpx", "aiohttp",
    "ssl", "ftplib", "telnetlib", "smtplib", "poplib", "imaplib",
    "websocket", "websockets",
}
BANNED_CALLS = {"eval", "exec", "__import__", "compile"}
SECRET_PATTERNS = [
    (re.compile(r"AKIA[0-9A-Z]{16}"), "AWS access key"),
    (re.compile(r"ghp_[0-9A-Za-z]{20,}"), "GitHub personal token"),
    (re.compile(r"gho_[0-9A-Za-z]{20,}"), "GitHub OAuth token"),
    (re.compile(r"sk-(live|test)-[0-9A-Za-z]{8,}"), "Stripe-style secret"),
    (re.compile(r"xox[baprs]-[0-9A-Za-z-]{8,}"), "Slack token"),
    (re.compile(r"-----BEGIN (?:RSA |OPENSSH |EC )?PRIVATE KEY-----"),
     "private key block"),
    (re.compile(r"(?i)\b(api[_-]?key|api[_-]?secret|secret[_-]?key)\b\s*[:=]\s*['\"][^'\"]{8,}"),
     "assigned secret value"),
]
RISKY_CSV_STARTS = ("=", "+", "-", "@", "\t", "\r", "\n",
                    "\uFF1D", "\uFF0B", "\uFF0D", "\uFF20")
MAX_SINGLE_FILE = 25 * 1024 * 1024
MAX_SKILL_BYTES = 30 * 1024 * 1024
MAX_FILES_PER_SKILL = 500


class Report:
    def __init__(self):
        self.errors = []
        self.warnings = []

    def error(self, check, path, message):
        self.errors.append({"check": check, "path": str(path), "message": message})

    def warn(self, check, path, message):
        self.warnings.append({"check": check, "path": str(path), "message": message})

    def ok(self, strict=False):
        if self.errors:
            return False
        return not (strict and self.warnings)


def _split_frontmatter(text, report, path):
    if not text.startswith("---\n"):
        report.error("frontmatter", path, "missing opening '---' fence")
        return None, text
    end = text.find("\n---\n", 4)
    if end == -1:
        report.error("frontmatter", path, "missing closing '---' fence")
        return None, text
    return text[4:end], text[end + 5:]


def _top_level_keys(frontmatter):
    return re.findall(r"^([A-Za-z0-9_-]+):", frontmatter, re.M)


def _field(frontmatter, name):
    match = re.search(r"^%s:\s*(.+)$" % re.escape(name), frontmatter, re.M)
    return match.group(1).strip() if match else None


def check_frontmatter(skill, root, report):
    path = root / "skills" / skill / "SKILL.md"
    try:
        text = path.read_text(encoding="utf-8")
    except OSError as exc:
        report.error("frontmatter", path, "unreadable: %s" % exc)
        return
    frontmatter, _body = _split_frontmatter(text, report, path)
    if frontmatter is None:
        return
    for key in _top_level_keys(frontmatter):
        if key not in ALLOWED_FRONTMATTER:
            report.error("frontmatter", path,
                         "extra field %r (Anthropic surfaces hard-error)" % key)
    name = _field(frontmatter, "name")
    if not name:
        report.error("frontmatter", path, "missing required 'name'")
    else:
        if len(name) > 64:
            report.error("frontmatter", path, "name exceeds 64 chars")
        if not NAME_RE.match(name):
            report.error("frontmatter", path,
                         "name %r violates lowercase alnum-hyphen shape" % name)
        if name != skill:
            report.error("frontmatter", path,
                         "name %r != directory %r" % (name, skill))
        if "<" in name or ">" in name:
            report.error("frontmatter", path, "name contains XML brackets")
        lowered = name.lower()
        if "anthropic" in lowered or "claude" in lowered:
            report.error("frontmatter", path, "name uses reserved word")
    description = _field(frontmatter, "description")
    if not description:
        report.error("frontmatter", path, "missing required 'description'")
    else:
        if not 1 <= len(description) <= 1024:
            report.error("frontmatter", path,
                         "description length %d outside 1-1024" % len(description))
        if "<" in description or ">" in description:
            report.error("frontmatter", path,
                         "description contains XML brackets (spec forbids tags)")
    compat = _field(frontmatter, "compatibility")
    if compat is not None and len(compat) > 500:
        report.error("frontmatter", path, "compatibility exceeds 500 chars")
    version = None
    meta_match = re.search(r"^metadata:\s*\n((?:[ ]+.+\n?)+)", frontmatter, re.M)
    if meta_match:
        ver = re.search(r"^\s+version:\s*['\"]?([^'\"\s]+)['\"]?",
                        meta_match.group(1), re.M)
        if ver:
            version = ver.group(1)
    if not version:
        report.error("frontmatter", path, "missing metadata.version")
    elif not SEMVER_RE.match(version):
        report.error("frontmatter", path,
                     "metadata.version %r is not semver" % version)
    allowed_tools = _field(frontmatter, "allowed-tools")
    if allowed_tools is not None and ("<" in allowed_tools or ">" in allowed_tools):
        report.error("frontmatter", path, "allowed-tools contains XML brackets")
    return version


def check_structure(skill, root, report):
    base = root / "skills" / skill
    skill_md = base / "SKILL.md"
    if not skill_md.is_file():
        report.error("structure", skill_md, "SKILL.md missing")
        return
    lines = skill_md.read_text(encoding="utf-8").splitlines()
    if len(lines) >= 500:
        report.error("structure", skill_md,
                     "SKILL.md has %d lines (>=500 spec guideline)" % len(lines))
    for sub in ("scripts", "references", "assets"):
        if not (base / sub).is_dir():
            report.error("structure", base / sub, "missing %s/ directory" % sub)
    for ref in REQUIRED_REFS.get(skill, DEFAULT_REQUIRED_REFS):
        if not (base / "references" / ref).is_file():
            report.error("structure", base / "references" / ref,
                         "missing required reference")
    assets = base / "assets"
    if assets.is_dir() and not any(assets.iterdir()):
        report.error("structure", assets, "assets/ is empty")
    wrapper = base / "scripts" / SKILL_WRAPPERS.get(skill, "")
    if SKILL_WRAPPERS.get(skill) and not wrapper.is_file():
        report.error("structure", wrapper, "missing CLI wrapper")
    for module in ENGINE_MODULES:
        if not (base / "scripts" / "finance_core" / module).is_file():
            report.error("structure", base / "scripts" / "finance_core" / module,
                         "missing vendored engine module")


REF_MENTION_RE = re.compile(r"`((?:scripts|references|assets)/[^`\s]+)`")


def check_refs(skill, root, report):
    base = root / "skills" / skill
    skill_md = base / "SKILL.md"
    if not skill_md.is_file():
        return
    text = skill_md.read_text(encoding="utf-8")
    for mention in sorted(set(REF_MENTION_RE.findall(text))):
        if mention.startswith("/") or ".." in mention.split("/"):
            report.error("refs", skill_md,
                         "non-relative ref %r (must stay in skill root)" % mention)
            continue
        target = base / mention
        if not target.exists():
            report.error("refs", skill_md,
                         "referenced file %r does not exist" % mention)
    for md_path in sorted(base.rglob("*.md")):
        for raw in md_path.read_text(encoding="utf-8").splitlines():
            for link in re.findall(r"\]\(([^)]+)\)", raw):
                if link.startswith(("http://", "https://", "#", "mailto:")):
                    continue
                target = (md_path.parent / link.split("#")[0]).resolve()
                try:
                    target.relative_to(base.resolve())
                except ValueError:
                    report.error("refs", md_path,
                                 "link %r escapes skill root" % link)


def _import_roots(tree):
    roots = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                roots.add(alias.name.split(".")[0])
        elif isinstance(node, ast.ImportFrom):
            if node.level:
                continue  # relative import: intra-package (finance_core.*)
            if node.module:
                roots.add(node.module.split(".")[0])
    return roots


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


def check_scripts(skill, root, report):
    base = root / "skills" / skill / "scripts"
    if not base.is_dir():
        return
    stdlib = _stdlib_names()
    for path in sorted(base.rglob("*.py")):
        try:
            tree = ast.parse(path.read_text(encoding="utf-8"))
        except SyntaxError as exc:
            report.error("scripts", path, "syntax error: %s" % exc)
            continue
        for root_mod in sorted(_import_roots(tree)):
            if root_mod in ("finance_core", "__future__"):
                continue
            if root_mod in NETWORK_MODULES or root_mod in (
                    "socket", "urllib", "requests", "httpx", "ssl"):
                report.error("scripts", path,
                             "network import %r (skills must be offline)" % root_mod)
            elif root_mod not in stdlib:
                report.error("scripts", path,
                             "non-stdlib import %r" % root_mod)
        for node in ast.walk(tree):
            if isinstance(node, ast.Call) and isinstance(node.func, ast.Name):
                if node.func.id in BANNED_CALLS:
                    report.error("scripts", path,
                                 "dynamic exec call %s()" % node.func.id)
            if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute):
                if node.func.attr in ("system", "popen", "check_output", "run"):
                    report.warn("scripts", path,
                                "shell/process call %s (must not run on user data)"
                                % node.func.attr)


def check_vendored(skill, root, report):
    for module in ENGINE_MODULES:
        package = root / "packages" / "finance-core" / "finance_core" / module
        vendored = (root / "skills" / skill / "scripts"
                    / "finance_core" / module)
        if not package.is_file() or not vendored.is_file():
            continue
        if package.read_bytes() != vendored.read_bytes():
            report.error("vendored", vendored,
                         "drift from packages/finance-core (run tooling/build)")


def check_csvs(root, report):
    csvs = sorted(root.glob("templates/*/*.csv"))
    if len(csvs) < 8:
        report.error("csv", root / "templates",
                     "expected >=8 template CSVs, found %d" % len(csvs))
    for path in csvs:
        if not path.with_suffix(".md").is_file():
            report.error("csv", path, "missing .md field documentation")
        try:
            with open(path, newline="", encoding="utf-8") as handle:
                for row in csv.reader(handle):
                    for cell in row:
                        if cell.startswith(RISKY_CSV_STARTS):
                            report.error(
                                "csv", path,
                                "formula-injection cell %r" % cell[:40])
        except OSError as exc:
            report.error("csv", path, "unreadable: %s" % exc)


def check_secrets(root, report):
    skip_dirs = {".git", "__pycache__", "dist"}
    for path in sorted(root.rglob("*")):
        if not path.is_file() or path.suffix == ".zip":
            continue
        if any(part in skip_dirs for part in path.parts):
            continue
        try:
            text = path.read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError):
            continue
        for pattern, label in SECRET_PATTERNS:
            if pattern.search(text):
                report.error("secrets", path,
                             "possible %s — remove before release" % label)


def check_sizes(skill, root, report):
    base = root / "skills" / skill
    if not base.is_dir():
        return
    files = [p for p in base.rglob("*") if p.is_file()]
    if len(files) >= MAX_FILES_PER_SKILL:
        report.error("sizes", base,
                     "%d files (>=%d OpenAI cap)"
                     % (len(files), MAX_FILES_PER_SKILL))
    total = 0
    for path in files:
        size = path.stat().st_size
        total += size
        if size > MAX_SINGLE_FILE:
            report.error("sizes", path,
                         "%d bytes exceeds 25MB single-file cap" % size)
    if total >= MAX_SKILL_BYTES:
        report.error("sizes", base,
                     "%d bytes exceeds 30MB uncompressed cap" % total)


def check_cli(skill, root, report):
    wrapper = (root / "skills" / skill / "scripts"
               / SKILL_WRAPPERS.get(skill, "missing.py"))
    if not wrapper.is_file():
        return
    for args in (["--help"], ["--list-commands"]):
        try:
            proc = subprocess.run(
                [sys.executable, str(wrapper)] + args,
                capture_output=True, timeout=60, text=True)
        except (OSError, subprocess.SubprocessError) as exc:
            report.error("cli", wrapper, "%s failed: %s" % (args, exc))
            continue
        if proc.returncode != 0:
            report.error("cli", wrapper,
                         "%s exited %d: %s" % (args, proc.returncode,
                                               proc.stderr[:200]))


def discover_skills(root):
    skills_dir = root / "skills"
    if not skills_dir.is_dir():
        return []
    return sorted(p.name for p in skills_dir.iterdir()
                  if p.is_dir() and (p / "SKILL.md").is_file())


def validate(root, run_cli=False):
    root = Path(root)
    report = Report()
    skills = discover_skills(root)
    if not skills:
        report.error("structure", root / "skills", "no skills found")
        return report
    for skill in skills:
        check_frontmatter(skill, root, report)
        check_structure(skill, root, report)
        check_refs(skill, root, report)
        check_scripts(skill, root, report)
        check_vendored(skill, root, report)
        check_sizes(skill, root, report)
        if run_cli:
            check_cli(skill, root, report)
    check_csvs(root, report)
    check_secrets(root, report)
    return report


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", default=".",
                        help="Repository root (default: current dir).")
    parser.add_argument("--json", action="store_true",
                        help="Emit machine-readable JSON.")
    parser.add_argument("--strict", action="store_true",
                        help="Warnings also fail.")
    parser.add_argument("--run-cli", action="store_true",
                        help="Also exercise each wrapper's --help/--list-commands.")
    args = parser.parse_args(argv)
    report = validate(args.root, run_cli=args.run_cli)
    passed = report.ok(strict=args.strict)
    if args.json:
        print(json.dumps({
            "ok": passed,
            "errors": report.errors,
            "warnings": report.warnings,
        }, indent=2))
    else:
        for item in report.errors:
            print("ERROR [%s] %s: %s"
                  % (item["check"], item["path"], item["message"]))
        for item in report.warnings:
            print("WARN  [%s] %s: %s"
                  % (item["check"], item["path"], item["message"]))
        print("%s: %d error(s), %d warning(s)"
              % ("PASS" if passed else "FAIL",
                 len(report.errors), len(report.warnings)))
    return 0 if passed else 1


if __name__ == "__main__":
    sys.exit(main())
