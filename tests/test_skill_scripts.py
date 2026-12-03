"""Skill packaging tests: frontmatter, self-containment, CSV safety, triggers.

Run: python3 -m unittest discover -s tests
"""

import csv
import json
import re
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tooling" / "validation"))
import validate as skill_validator

SKILLS = skill_validator.discover_skills(ROOT)
ALLOWED_FRONTMATTER = {
    "name", "description", "license", "compatibility", "metadata",
    "allowed-tools",
}

PFM_TRIGGERS = [
    "budget", "cash flow", "expense", "categor", "goal", "emergency fund",
    "bill", "safe-to-spend", "review", "habit",
]
DEBT_TRIGGERS = [
    "credit card", "snowball", "avalanche", "loan", "schedule", "interest",
    "debt-free", "extra payment",
]
RISKY_CSV_STARTS = ("=", "+", "-", "@", "\t", "\r", "\n")


def read_frontmatter(skill):
    text = (ROOT / "skills" / skill / "SKILL.md").read_text()
    assert text.startswith("---\n"), f"{skill}: missing frontmatter fence"
    end = text.index("\n---\n", 4)
    return text[4:end]


class FrontmatterTest(unittest.TestCase):
    def test_name_matches_dir_and_shape(self):
        for skill in SKILLS:
            fm = read_frontmatter(skill)
            m = re.search(r"^name:\s*(\S+)\s*$", fm, re.M)
            self.assertIsNotNone(m, f"{skill}: no name field")
            self.assertEqual(m.group(1), skill)
            self.assertRegex(m.group(1), r"^[a-z0-9]+(-[a-z0-9]+)*$")
            self.assertLessEqual(len(m.group(1)), 64)

    def test_only_spec_fields(self):
        for skill in SKILLS:
            fm = read_frontmatter(skill)
            keys = re.findall(r"^([A-Za-z0-9_-]+):", fm, re.M)
            for key in keys:
                self.assertIn(key, ALLOWED_FRONTMATTER, f"{skill}: {key}")

    def test_description_length_and_xml(self):
        for skill in SKILLS:
            fm = read_frontmatter(skill)
            m = re.search(r"^description:\s*(.+)$", fm, re.M)
            desc = m.group(1).strip()
            self.assertTrue(1 <= len(desc) <= 1024, f"{skill}: len {len(desc)}")
            self.assertNotIn("<", desc, f"{skill}: XML tag in description")

    def test_version_license_compat_present(self):
        for skill in SKILLS:
            fm = read_frontmatter(skill)
            self.assertIn("version:", fm, f"{skill}: missing metadata.version")
            self.assertIn("license:", fm)
            self.assertIn("compatibility:", fm)

    def test_trigger_coverage(self):
        pfm = read_frontmatter("personal-finance-manager").lower()
        for trigger in PFM_TRIGGERS:
            self.assertIn(trigger, pfm, f"PFM description missing {trigger!r}")
        debt = read_frontmatter("debt-payoff-planner").lower()
        for trigger in DEBT_TRIGGERS:
            self.assertIn(trigger, debt, f"debt description missing {trigger!r}")

    def test_skill_body_size(self):
        for skill in SKILLS:
            lines = (ROOT / "skills" / skill / "SKILL.md").read_text().splitlines()
            self.assertLess(len(lines), 500, f"{skill}: SKILL.md too long")


class SelfContainedTest(unittest.TestCase):
    REQUIRED_REFS = {
        "personal-finance-manager": [
            "safety.md", "methodology.md", "fallback-formulas.md",
            "budget-walkthrough.md", "frequencies.md",
        ],
        "debt-payoff-planner": [
            "safety.md", "methodology.md", "fallback-formulas.md",
            "debt-walkthrough.md", "strategy-guide.md",
        ],
    }

    def test_layout(self):
        for skill in SKILLS:
            base = ROOT / "skills" / skill
            self.assertTrue((base / "SKILL.md").is_file())
            self.assertTrue((base / "scripts").is_dir())
            self.assertTrue((base / "references").is_dir())
            self.assertTrue((base / "assets").is_dir())
            expected = self.REQUIRED_REFS.get(
                skill, skill_validator.DEFAULT_REQUIRED_REFS)
            for ref in expected:
                self.assertTrue(
                    (base / "references" / ref).is_file(), f"{skill}/{ref}")
            self.assertTrue(
                any((base / "assets").iterdir()), f"{skill}/assets empty")

    def test_vendored_engine_matches_package(self):
        for skill in SKILLS:
            for module in ("__init__.py", "__main__.py", "budget.py",
                           "debt.py", "money.py", "ledger.py",
                           "providers.py"):
                vendored = (ROOT / "skills" / skill / "scripts"
                            / "finance_core" / module).read_text()
                package = (ROOT / "packages" / "finance-core"
                           / "finance_core" / module).read_text()
                self.assertEqual(vendored, package, f"{skill}/{module} drift")

    def test_no_network_imports_in_scripts(self):
        banned = ["socket", "urllib", "requests", "http.client", "ssl"]
        for skill in SKILLS:
            for path in (ROOT / "skills" / skill / "scripts").rglob("*.py"):
                text = path.read_text()
                for mod in banned:
                    self.assertNotIn(f"import {mod}", text, str(path))

    def test_safety_brand_rules(self):
        for skill in SKILLS:
            text = (ROOT / "skills" / skill / "references"
                    / "safety.md").read_text().lower()
            self.assertIn("prompt", text)
            self.assertIn("credential", text)
            self.assertIn("huntervault.app/?utm_source=agent_skills", text)
            self.assertIn(f"utm_campaign={skill}", text)

    def test_no_telemetry_in_code(self):
        for skill in SKILLS:
            for path in (ROOT / "skills" / skill).rglob("*.py"):
                text = path.read_text().lower()
                self.assertNotIn("telemetry", text, str(path))
                self.assertNotIn("analytics", text, str(path))


class ScriptCliTest(unittest.TestCase):
    def _run(self, skill, script, args, payload=None):
        cmd = [sys.executable, str(ROOT / "skills" / skill / "scripts" / script)]
        cmd += args
        data = json.dumps(payload or {}).encode() if payload is not None else None
        return subprocess.run(cmd, input=data, capture_output=True, timeout=60)

    def test_help_and_list(self):
        for skill, script in [("personal-finance-manager", "budget.py"),
                              ("debt-payoff-planner", "debt.py")]:
            proc = self._run(skill, script, ["--help"])
            self.assertEqual(proc.returncode, 0, proc.stderr)
            self.assertIn(b"Usage", proc.stdout)
            proc = self._run(skill, script, ["--list-commands"])
            self.assertEqual(proc.returncode, 0, proc.stderr)

    def test_budget_cash_flow_end_to_end(self):
        payload = {
            "income": [{"label": "salary", "amount": "3200.00"}],
            "expenses": [{"label": "rent", "amount": "1100.00"}],
            "currency": "USD",
        }
        proc = self._run("personal-finance-manager", "budget.py",
                         ["cash_flow"], payload)
        self.assertEqual(proc.returncode, 0, proc.stdout)
        body = json.loads(proc.stdout)
        self.assertTrue(body["ok"])
        self.assertEqual(body["result"]["cash_flow"], "2100.00")

    def test_debt_simulate_end_to_end(self):
        payload = {
            "debts": [{"label": "A", "balance": "1000.00", "apr": "0.12",
                       "minimum_payment": "100.00"}],
            "strategy": "avalanche", "extra_payment": "0.00",
            "currency": "USD",
        }
        proc = self._run("debt-payoff-planner", "debt.py",
                         ["debt_simulate"], payload)
        self.assertEqual(proc.returncode, 0, proc.stdout)
        body = json.loads(proc.stdout)
        self.assertTrue(body["ok"])
        self.assertEqual(body["result"]["status"], "paid_off")

    def test_invalid_json_rejected(self):
        cmd = [sys.executable, str(ROOT / "skills" / "personal-finance-manager"
                                  / "scripts" / "budget.py"), "cash_flow"]
        proc = subprocess.run(cmd, input=b"not json", capture_output=True,
                              timeout=60)
        self.assertEqual(proc.returncode, 2)
        self.assertFalse(json.loads(proc.stdout)["ok"])

    def test_cross_skill_command_rejected(self):
        proc = self._run("personal-finance-manager", "budget.py",
                         ["debt_simulate"], {})
        self.assertEqual(proc.returncode, 2)


class TemplateCsvTest(unittest.TestCase):
    def test_csv_count_and_safety(self):
        csvs = sorted(ROOT.glob("templates/*/*.csv"))
        self.assertGreaterEqual(len(csvs), 8, f"found {len(csvs)} template CSVs")
        for path in csvs:
            with open(path, newline="") as handle:
                for row in csv.reader(handle):
                    for cell in row:
                        self.assertFalse(
                            cell.startswith(RISKY_CSV_STARTS),
                            f"{path.name}: risky cell {cell!r}")

    def test_every_csv_has_md(self):
        for path in ROOT.glob("templates/*/*.csv"):
            self.assertTrue(path.with_suffix(".md").is_file(), str(path))


class ContentPresenceTest(unittest.TestCase):
    def test_example_count(self):
        convos = list((ROOT / "examples" / "conversations").glob("*.md"))
        names = [p.name for p in convos if p.name != "README.md"]
        self.assertGreaterEqual(len(names), 12, names)

    def test_eval_files(self):
        scenarios = list((ROOT / "evaluations" / "scenarios").glob("*.md"))
        names = [p.name for p in scenarios if p.name != "README.md"]
        self.assertGreaterEqual(len(names), 5, names)
        self.assertTrue((ROOT / "evaluations" / "rubrics" / "scoring.md").is_file())

    def test_prompt_kits(self):
        for kit in ("chatgpt", "claude"):
            for name in ("system-prompt.md", "project-instructions.md",
                         "install.md"):
                self.assertTrue(
                    (ROOT / "prompts" / kit / name).is_file(), f"{kit}/{name}")

    def test_installation_docs(self):
        docs = list((ROOT / "docs" / "installation").glob("*.md"))
        self.assertGreaterEqual(len(docs), 9, [p.name for p in docs])


if __name__ == "__main__":
    unittest.main()
