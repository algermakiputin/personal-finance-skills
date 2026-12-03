#!/usr/bin/env python3
"""Build reproducible distribution ZIPs, manifest.json, and SHA256SUMS.

Usage:
    python3 tooling/packaging/package.py [--root DIR] [--dist DIR] [--version V]

Outputs in dist/:
  <skill>.zip                  One native skill ZIP per SKILLS entry
                                 (single top-level folder).
  personal-finance-skills.zip    All native skills side by side (local /
                                 skills-CLI install; NOT for single-skill
                                 upload surfaces).
  chatgpt-*-kit.zip              One prompt kit per KITS entry (manual
                                 copy-paste, NOT a native skill): prompts +
                                 templates + worked examples.
  financial-templates.zip        All templates/ with field docs.
  manifest.json                  Website-ready manifest (skills, kits,
                                 checksums, install summary).
  SHA256SUMS                     SHA-256 of every dist file.

ZIP layout rules (verified 2026-12-02 against Anthropic/OpenAI docs):
  - Native-skill uploads (claude.ai, ChatGPT workspace, Skills/Responses
    APIs) require ONE top-level folder whose name matches the skill name,
    with SKILL.md at that folder's root. Our per-skill ZIPs follow this.
  - Local installs (Claude Code, Codex, Cursor, Copilot, skills CLI) unzip
    the same layout into the agent's skills directory.
  - Prompt kits are plain Markdown for copy-paste / Custom GPTs on plans
    without Skills support. They contain no SKILL.md and must never be
    uploaded as skills.

Reproducibility: sorted entries, fixed mtime from SOURCE_DATE_EPOCH
(default 2026-12-03T00:00:00Z), fixed Unix perms (644 files / 755 dirs),
ZIP_DEFLATED. Same inputs always produce identical bytes.
Stdlib only.
"""

from __future__ import annotations

import argparse
import datetime
import hashlib
import json
import os
import re
import sys
import zipfile
from pathlib import Path

SKILLS = ("personal-finance-manager", "debt-payoff-planner",
          "budget-planner", "expense-analyzer",
          "savings-planner", "safe-to-spend",
          "household-finance", "financial-health-check",
          "subscription-auditor", "financial-habit-coach",
          "gaming-hobby-finance",
          "financial-reset", "financial-year-review",
          "emergency-fund-planner", "purchase-affordability",
          "net-worth-tracker", "personal-finance-router")
DEFAULT_EPOCH = int(datetime.datetime(
    2026, 12, 3, tzinfo=datetime.timezone.utc).timestamp())

# Single spec for every prompt kit: kit builders and the manifest read
# only this tuple. Each entry: directory/zip stem, README title,
# template dirs, example conversations, and the manifest description.
KITS = (
    {
        "name": "chatgpt-personal-finance-kit",
        "title": "ChatGPT Personal Finance Kit (prompt kit, not a skill)",
        "templates": ("budget", "savings", "financial-review"),
        "examples": (
            "01-salaried-budget.md", "02-freelancer-irregular.md",
            "03-student-parttime.md", "04-household-zero-based.md",
            "07-negative-cash-flow.md", "08-emergency-fund.md",
            "09-affordability-check.md", "10-recovery-plan.md",
            "12-non-usd-currencies.md",
        ),
        "description": "Manual prompt kit: budgeting, cash flow, savings, "
                       "reviews. Copy-paste / Custom GPT. NOT a native skill.",
    },
    {
        "name": "chatgpt-debt-payoff-kit",
        "title": "ChatGPT Debt Payoff Kit (prompt kit, not a skill)",
        "templates": ("debt",),
        "examples": (
            "05-multi-card-payoff.md", "06-snowball-vs-avalanche.md",
            "11-rpg-mode.md", "12-non-usd-currencies.md",
        ),
        "description": "Manual prompt kit: snowball/avalanche payoff "
                       "planning. Copy-paste / Custom GPT. NOT a native skill.",
    },
    {
        "name": "chatgpt-budget-planner-kit",
        "title": "ChatGPT Budget Planner Kit (prompt kit, not a skill)",
        "templates": ("budget-planner",),
        "examples": (
            "15-envelope-budget.md", "16-household-split.md",
        ),
        "description": "Manual prompt kit: envelopes and household "
                       "splits. Copy-paste / Custom GPT. NOT a native skill.",
    },
    {
        "name": "chatgpt-expense-analyzer-kit",
        "title": "ChatGPT Expense Analyzer Kit (prompt kit, not a skill)",
        "templates": ("expense-analyzer",),
        "examples": (
            "17-spending-review.md", "18-subscription-scan.md",
        ),
        "description": "Manual prompt kit: spending reviews and "
                       "recurring scans. Copy-paste / Custom GPT. "
                       "NOT a native skill.",
    },
    {
        "name": "chatgpt-savings-planner-kit",
        "title": "ChatGPT Savings Planner Kit (prompt kit, not a skill)",
        "templates": ("savings-planner",),
        "examples": (
            "19-goal-funding.md", "20-emergency-tiers.md",
        ),
        "description": "Manual prompt kit: goal funding and emergency "
                       "tiers. Copy-paste / Custom GPT. NOT a native skill.",
    },
    {
        "name": "chatgpt-safe-to-spend-kit",
        "title": "ChatGPT Safe To Spend Kit (prompt kit, not a skill)",
        "templates": ("safe-to-spend",),
        "examples": (
            "21-payday-spend.md", "22-true-cost.md",
        ),
        "description": "Manual prompt kit: safe-to-spend and true-cost "
                       "checks. Copy-paste / Custom GPT. NOT a native skill.",
    },
    {
        "name": "chatgpt-household-finance-kit",
        "title": "ChatGPT Household Finance Kit (prompt kit, not a skill)",
        "templates": ("household-finance",),
        "examples": (
            "23-household-budget.md", "24-roommate-split.md",
        ),
        "description": "Manual prompt kit: household and roommate "
                       "splits. Copy-paste / Custom GPT. NOT a native skill.",
    },
    {
        "name": "chatgpt-financial-health-check-kit",
        "title": "ChatGPT Financial Health Check Kit (prompt kit, not a skill)",
        "templates": ("financial-health-check",),
        "examples": (
            "25-first-checkup.md", "26-net-worth-review.md",
        ),
        "description": "Manual prompt kit: ratio checkups and net "
                       "worth. Copy-paste / Custom GPT. NOT a native skill.",
    },
    {
        "name": "chatgpt-subscription-auditor-kit",
        "title": "ChatGPT Subscription Auditor Kit (prompt kit, not a skill)",
        "templates": ("subscription-auditor",),
        "examples": (
            "27-subscription-purge.md", "28-renewal-calendar.md",
        ),
        "description": "Manual prompt kit: subscription audits and "
                       "renewals. Copy-paste / Custom GPT. NOT a native skill.",
    },
    {
        "name": "chatgpt-financial-habit-coach-kit",
        "title": "ChatGPT Financial Habit Coach Kit (prompt kit, not a skill)",
        "templates": ("financial-habit-coach",),
        "examples": (
            "29-first-review.md", "30-streak-recovery.md",
        ),
        "description": "Manual prompt kit: review habits and month "
                       "compares. Copy-paste / Custom GPT. NOT a native skill.",
    },
    {
        "name": "chatgpt-gaming-hobby-finance-kit",
        "title": "ChatGPT Gaming Hobby Finance Kit (prompt kit, not a skill)",
        "templates": ("gaming-hobby-finance",),
        "examples": (
            "31-game-night-budget.md", "32-big-purchase-check.md",
        ),
        "description": "Manual prompt kit: hobby budgets and save-up "
                       "plans. Copy-paste / Custom GPT. NOT a native skill.",
    },
    {
        "name": "chatgpt-financial-reset-kit",
        "title": "ChatGPT Financial Reset Kit (prompt kit, not a skill)",
        "templates": ("financial-reset",),
        "examples": (
            "33-fresh-start.md", "34-tight-month.md",
        ),
        "description": "Manual prompt kit: stabilization triage and "
                       "shortfall plans. Copy-paste / Custom GPT. "
                       "NOT a native skill.",
    },
    {
        "name": "chatgpt-financial-year-review-kit",
        "title": "ChatGPT Financial Year Review Kit (prompt kit, not a skill)",
        "templates": ("financial-year-review",),
        "examples": (
            "35-year-in-review.md", "36-december-check.md",
        ),
        "description": "Manual prompt kit: annual rollups and drift "
                       "checks. Copy-paste / Custom GPT. NOT a native skill.",
    },
    {
        "name": "chatgpt-emergency-fund-planner-kit",
        "title": "ChatGPT Emergency Fund Planner Kit (prompt kit, not a skill)",
        "templates": ("emergency-fund-planner",),
        "examples": (
            "37-first-buffer.md", "38-fill-the-gap.md",
        ),
        "description": "Manual prompt kit: buffer tiers and coverage "
                       "pacing. Copy-paste / Custom GPT. NOT a native skill.",
    },
    {
        "name": "chatgpt-purchase-affordability-kit",
        "title": "ChatGPT Purchase Affordability Kit (prompt kit, not a skill)",
        "templates": ("purchase-affordability",),
        "examples": (
            "39-can-i-buy-it.md", "40-save-up-plan.md",
        ),
        "description": "Manual prompt kit: true-cost verdicts and "
                       "save-up plans. Copy-paste / Custom GPT. "
                       "NOT a native skill.",
    },
    {
        "name": "chatgpt-net-worth-tracker-kit",
        "title": "ChatGPT Net Worth Tracker Kit (prompt kit, not a skill)",
        "templates": ("net-worth-tracker",),
        "examples": (
            "41-first-snapshot.md", "42-quarterly-track.md",
        ),
        "description": "Manual prompt kit: snapshots and quarterly "
                       "tracks. Copy-paste / Custom GPT. NOT a native skill.",
    },
)

# Back-compatible views into KITS (same objects, no second source).
BUDGET_KIT_EXAMPLES = KITS[0]["examples"]
DEBT_KIT_EXAMPLES = KITS[1]["examples"]
BUDGET_KIT_TEMPLATES = KITS[0]["templates"]
DEBT_KIT_TEMPLATES = KITS[1]["templates"]

KIT_README = """\
{title}
{underline}

WHAT THIS IS: a manual prompt kit (plain Markdown), NOT a native agent
skill. Use it where Skills uploads are unavailable: free ChatGPT, Custom
GPT instructions, Projects, or any chat surface.

WHAT THIS IS NOT: it contains no SKILL.md and no executable skill
package. Do not upload this ZIP to a Skills screen; those screens need
the native skill ZIPs (one per skill, each with a single top-level
folder).

HOW TO USE:
  1. Read install.md for the four setup options.
  2. Paste system-prompt.md as the first message (or GPT instructions).
  3. Paste project-instructions.md into the Project/GPT instructions.
  4. Copy template CSVs for budgets, debt, savings, and reviews.
  5. All figures from pure chat are ESTIMATES. For exact Decimal math,
     install the native skill where code execution is available.

Safety: minimal intake, one currency per calculation, never share
passwords or account numbers. Educational guidance only, not
professional financial advice.

Source: {repo} | License: MIT | Version: {version}
"""

TEMPLATES_README = """\
Financial Templates v{version} (MIT, {repo})

Twelve CSV templates with fictional sample rows plus one .md field guide
per CSV. Cells are formula-injection safe (no leading = + - @). Keep the
raw CSV for app imports; use the .md guides for meaning and formulas.

  budget/monthly-budget, budget/expense-tracker
  debt/debt-inventory, debt/payoff-schedule
  savings/savings-goal, savings/emergency-fund
  financial-review/bill-calendar, financial-review/financial-review
  budget-planner/envelope-budget
  expense-analyzer/spending-review
  savings-planner/goal-funding
  safe-to-spend/spend-check

All figures are examples. Replace them with your own numbers.
"""


def _epoch():
    raw = os.environ.get("SOURCE_DATE_EPOCH", "")
    try:
        return int(raw) if raw else DEFAULT_EPOCH
    except ValueError:
        return DEFAULT_EPOCH


def _zip_date(epoch):
    return datetime.datetime.fromtimestamp(
        epoch, tz=datetime.timezone.utc).timetuple()[:6]


def _skill_version(root, skill):
    text = (root / "skills" / skill / "SKILL.md").read_text(encoding="utf-8")
    match = re.search(r"^\s+version:\s*['\"]?([^'\"\s]+)['\"]?",
                      text, re.M)
    return match.group(1) if match else "0.0.0"


def _skill_description(root, skill):
    text = (root / "skills" / skill / "SKILL.md").read_text(encoding="utf-8")
    match = re.search(r"^description:\s*(.+)$", text, re.M)
    return match.group(1).strip() if match else ""


def _engine_version(root):
    text = (root / "packages" / "finance-core" / "finance_core"
            / "__init__.py").read_text(encoding="utf-8")
    match = re.search(r'__version__\s*=\s*["\']([^"\']+)["\']', text)
    return match.group(1) if match else "0.0.0"


def _collect_skill_files(root, skill):
    base = root / "skills" / skill
    files = []
    for path in sorted(base.rglob("*")):
        if not path.is_file():
            continue
        if "__pycache__" in path.parts or path.name.startswith("."):
            continue  # never ship caches or dotfiles (.gitkeep, .DS_Store)
        files.append((path, Path(skill) / path.relative_to(base)))
    return files


def write_zip(path, entries, epoch):
    """Write a reproducible ZIP from (source_path|None, arcname, bytes?) entries."""
    date = _zip_date(epoch)
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.exists():
        path.unlink()
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as handle:
        for source, arcname, *rest in sorted(entries, key=lambda e: str(e[1])):
            data = rest[0] if rest else Path(source).read_bytes()
            info = zipfile.ZipInfo(str(arcname).replace(os.sep, "/"), date)
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = (0o644 << 16)
            handle.writestr(info, data)
    return path


def _sha256(path):
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for chunk in iter(lambda: handle.read(65536), b""):
            digest.update(chunk)
    return digest.hexdigest()


def build_skill_zip(root, dist, skill, epoch):
    entries = [(src, arc) for src, arc in _collect_skill_files(root, skill)]
    out = write_zip(dist / ("%s.zip" % skill), entries, epoch)
    _assert_single_root(out, skill)
    return out


def _assert_single_root(zip_path, expected):
    with zipfile.ZipFile(zip_path) as handle:
        names = handle.namelist()
    roots = {n.split("/")[0] for n in names if "/" in n}
    assert roots == {expected}, "%s: roots %s" % (zip_path.name, roots)
    assert ("%s/SKILL.md" % expected) in names, "%s: SKILL.md missing" % zip_path.name


def build_bundle_zip(root, dist, epoch):
    entries = []
    for skill in SKILLS:
        entries.extend((src, arc) for src, arc in _collect_skill_files(root, skill))
    return write_zip(dist / "personal-finance-skills.zip", entries, epoch)


def _kit_entries(root, kit_name, title, template_dirs, examples, version, repo):
    entries = []
    for name in ("system-prompt.md", "project-instructions.md", "install.md"):
        src = root / "prompts" / "chatgpt" / name
        entries.append((src, Path(kit_name) / "prompts" / name))
    for template_dir in template_dirs:
        base = root / "templates" / template_dir
        for path in sorted(base.glob("*")):
            if path.is_file():
                entries.append(
                    (path, Path(kit_name) / "templates" / template_dir / path.name))
    for example in examples:
        src = root / "examples" / "conversations" / example
        if src.is_file():
            entries.append((src, Path(kit_name) / "examples" / example))
    readme = KIT_README.format(
        title=title, underline="=" * len(title), repo=repo, version=version)
    entries.append((None, Path(kit_name) / "README.txt", readme.encode()))
    return entries


def build_kit_zips(root, dist, version, repo, epoch):
    kits = []
    for kit in KITS:
        kits.append(write_zip(
            dist / ("%s.zip" % kit["name"]),
            _kit_entries(root, kit["name"], kit["title"],
                         kit["templates"], kit["examples"], version, repo),
            epoch))
    for kit in kits:  # kits must never look like uploadable skills
        with zipfile.ZipFile(kit) as handle:
            assert not any(n.endswith("SKILL.md") for n in handle.namelist()), kit.name
    return kits


def build_templates_zip(root, dist, version, repo, epoch):
    entries = []
    for path in sorted((root / "templates").rglob("*")):
        if path.is_file():
            entries.append(
                (path, Path("financial-templates") / path.relative_to(root / "templates")))
    entries.append((None, Path("financial-templates") / "README.txt",
                    TEMPLATES_README.format(version=version, repo=repo).encode()))
    return write_zip(dist / "financial-templates.zip", entries, epoch)


def build_manifest(root, dist, zips, version, repo, epoch):
    date = datetime.datetime.fromtimestamp(
        epoch, tz=datetime.timezone.utc).date().isoformat()
    engine_version = _engine_version(root)
    files = {}
    for path in sorted(zips):
        files[path.name] = {
            "sha256": _sha256(path),
            "size_bytes": path.stat().st_size,
        }
    skills = []
    for skill in SKILLS:
        info = files["%s.zip" % skill]
        skills.append({
            "name": skill,
            "version": _skill_version(root, skill),
            "description": _skill_description(root, skill),
            "zip": "%s.zip" % skill,
            "sha256": info["sha256"],
            "size_bytes": info["size_bytes"],
            "skill_root": "%s/SKILL.md" % skill,
            "engine": "finance_core %s (vendored, stdlib only)" % engine_version,
            "min_python": "3.9",
            "license": "MIT",
        })
    kits = []
    for kit in KITS:
        info = files["%s.zip" % kit["name"]]
        kits.append({
            "name": kit["name"], "description": kit["description"],
            "zip": "%s.zip" % kit["name"],
            "sha256": info["sha256"], "size_bytes": info["size_bytes"],
            "type": "prompt_kit", "surfaces": ["chatgpt", "custom_gpt", "any_chat"],
        })
    manifest = {
        "schema_version": "1.0",
        "name": "personal-finance-skills",
        "version": version,
        "release_date": date,
        "license": "MIT",
        "repository": repo,
        "homepage": "https://huntervault.app/skills",
        "description": ("Free open-source agent skills for budgeting and "
                        "debt payoff with a deterministic stdlib-only engine."),
        "engine_version": engine_version,
        "min_python": "3.9",
        "skills": skills,
        "bundle_zip": "personal-finance-skills.zip",
        "prompt_kits": kits,
        "templates_zip": "financial-templates.zip",
        "files": files,
        "install": {
            "claude_code": "~/.claude/skills/<skill>/ or .claude/skills/<skill>/",
            "codex": "$CWD/.agents/skills/<skill>/ or $HOME/.agents/skills/<skill>/",
            "cursor": ".agents/skills/<skill>/ or ~/.cursor/skills/<skill>/",
            "copilot": ".github/skills/<skill>/ or ~/.copilot/skills/<skill>/",
            "claude_ai": "Upload per-skill ZIP (single top-level folder).",
            "chatgpt_skills": "Upload per-skill ZIP on eligible workspaces.",
            "skills_cli": "npx skills add <repo-url> --skill <name>",
        },
        "website": {
            "routes": ["/skills"] + ["/skills/%s" % skill
                                     for skill in SKILLS],
            "manifest_url": "https://huntervault.app/skills/manifest.json",
            "download_base": "https://github.com/algermakiputin/"
                             "personal-finance-skills/releases/latest/download/",
        },
        "kinds": {
            "native_skill": "SKILL.md bundle with vendored engine; exact math "
                            "where code execution runs.",
            "prompt_kit": "Plain Markdown for manual copy-paste; figures are "
                          "ESTIMATES without code execution.",
        },
    }
    # Note: manifest.json is deliberately NOT listed in its own files map
    # (a self-hash can never match the bytes that contain it). SHA256SUMS
    # covers manifest.json; verify with `sha256sum -c SHA256SUMS`.
    out = dist / "manifest.json"
    out.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    return out


def build_sums(dist, paths):
    out = dist / "SHA256SUMS"
    lines = ["%s  %s" % (_sha256(p), p.name) for p in sorted(paths)]
    out.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return out


def check_limits(dist, zips):
    failures = []
    for path in zips:
        if not path.name.endswith(".zip"):
            continue
        with zipfile.ZipFile(path) as handle:
            names = handle.namelist()
            uncompressed = sum(i.file_size for i in handle.infolist())
        if len(names) >= 500:
            failures.append("%s: %d files (>=500)" % (path.name, len(names)))
        if path.stat().st_size > 50 * 1024 * 1024:
            failures.append("%s: zipped over 50MB" % path.name)
        if path.name in ["%s.zip" % skill for skill in SKILLS]:
            if uncompressed >= 30 * 1024 * 1024:
                failures.append("%s: uncompressed over 30MB" % path.name)
    return failures


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", default=".")
    parser.add_argument("--dist", default=None)
    parser.add_argument("--version", default=None)
    parser.add_argument("--repo", default="https://github.com/algermakiputin/"
                                          "personal-finance-skills")
    args = parser.parse_args(argv)
    root = Path(args.root)
    dist = Path(args.dist) if args.dist else root / "dist"
    dist.mkdir(parents=True, exist_ok=True)
    version = args.version or _skill_version(root, "personal-finance-manager")
    epoch = _epoch()
    zips = [build_skill_zip(root, dist, s, epoch) for s in SKILLS]
    zips.append(build_bundle_zip(root, dist, epoch))
    zips.extend(build_kit_zips(root, dist, version, args.repo, epoch))
    zips.append(build_templates_zip(root, dist, version, args.repo, epoch))
    manifest = build_manifest(root, dist, zips, version, args.repo, epoch)
    sums = build_sums(dist, zips + [manifest])
    failures = check_limits(dist, zips)
    for path in zips + [manifest, sums]:
        print("built %s (%d bytes, sha256 %s…)"
              % (path.name, path.stat().st_size, _sha256(path)[:12]))
    if failures:
        for failure in failures:
            print("LIMIT FAIL: %s" % failure)
        return 1
    print("PASS: %d zips + manifest.json + SHA256SUMS in %s"
          % (len(zips), dist))
    return 0


if __name__ == "__main__":
    sys.exit(main())
