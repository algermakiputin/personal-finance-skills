"""Wave C2 tests: 4 P1 skills (content presence + wrapper CLI end-to-end).

Run: python3 -m unittest discover -s tests
"""

import json
import os
import re
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tooling" / "validation"))
sys.path.insert(0, str(ROOT / "tooling" / "packaging"))
sys.path.insert(0, str(ROOT / "packages" / "finance-core"))
import validate as skill_validator
import package as packager

NEW_SKILLS = {
    "budget-planner": {
        "wrapper": "planner.py",
        "walkthrough": "envelope-walkthrough.md",
        "examples": ("15-envelope-budget.md", "16-household-split.md"),
        "template": ("budget-planner", "envelope-budget.csv"),
        "e2e": ("budget_envelopes",
                {"envelopes": [{"label": "Food", "planned": "500.00",
                                "spent": "320.00", "rollover": "carry"}],
                 "currency": "USD"},
                ("envelopes", 0, "rollover_amount"), "180.00"),
    },
    "expense-analyzer": {
        "wrapper": "analyzer.py",
        "walkthrough": "review-walkthrough.md",
        "examples": ("17-spending-review.md", "18-subscription-scan.md"),
        "template": ("expense-analyzer", "spending-review.csv"),
        "e2e": ("health_bundle",
                {"income": [{"label": "pay", "amount": "5000.00"}],
                 "savings": "800.00",
                 "debt_payments": [{"label": "card", "amount": "300.00"}],
                 "emergency_savings": "6000.00",
                 "essential_expenses": [{"label": "ess",
                                         "amount": "2500.00"}],
                 "currency": "USD"},
                ("savings_band",), "building"),
    },
    "savings-planner": {
        "wrapper": "savings.py",
        "walkthrough": "goals-walkthrough.md",
        "examples": ("19-goal-funding.md", "20-emergency-tiers.md"),
        "template": ("savings-planner", "goal-funding.csv"),
        "e2e": ("goals_allocate",
                {"available": "1000.00",
                 "goals": [{"label": "E", "target": "3000.00",
                            "current": "2000.00", "priority": 1}],
                 "currency": "USD"},
                ("allocations", 0, "allocated"), "1000.00"),
    },
    "safe-to-spend": {
        "wrapper": "spend.py",
        "walkthrough": "spend-walkthrough.md",
        "examples": ("21-payday-spend.md", "22-true-cost.md"),
        "template": ("safe-to-spend", "spend-check.csv"),
        "e2e": ("affordability_true_cost",
                {"price": "100.00", "tax_rate": "0.10",
                 "safe_to_spend": "200.00", "currency": "USD"},
                ("verdict",), "affordable"),
    },
}


def read_frontmatter(skill):
    text = (ROOT / "skills" / skill / "SKILL.md").read_text()
    return text[4:text.index("\n---\n", 4)]


def run_wrapper(skill, script, args, payload=None):
    cmd = [sys.executable, str(ROOT / "skills" / skill / "scripts" / script)]
    cmd += args
    data = json.dumps(payload or {}).encode() if payload is not None else None
    return subprocess.run(cmd, input=data, capture_output=True, timeout=60)


class C2FrontmatterTest(unittest.TestCase):
    def test_name_version_description(self):
        for skill in NEW_SKILLS:
            fm = read_frontmatter(skill)
            name = re.search(r"^name:\s*(\S+)\s*$", fm, re.M).group(1)
            self.assertEqual(name, skill)
            self.assertIn('version: "1.2.0"', fm, skill)
            desc = re.search(r"^description:\s*(.+)$", fm, re.M).group(1)
            self.assertLessEqual(len(desc), 1024, skill)
            self.assertNotIn("<", desc, skill)

    def test_disambiguation(self):
        for skill in NEW_SKILLS:
            fm = read_frontmatter(skill).lower()
            self.assertIn("personal-finance-manager", fm, skill)
            for sibling in NEW_SKILLS:
                if sibling != skill:
                    self.assertIn(sibling, fm, "%s missing %s" % (skill, sibling))

    def test_trigger_verbs(self):
        triggers = {
            "budget-planner": ["budget", "envelope", "split"],
            "expense-analyzer": ["spending", "recurring", "net worth"],
            "savings-planner": ["saving", "emergency", "goal"],
            "safe-to-spend": ["afford", "safe-to-spend", "true cost"],
        }
        for skill, words in triggers.items():
            fm = read_frontmatter(skill).lower()
            for word in words:
                self.assertIn(word, fm, "%s missing %r" % (skill, word))


class C2ContentTest(unittest.TestCase):
    def test_layout_and_refs(self):
        for skill, spec in NEW_SKILLS.items():
            base = ROOT / "skills" / skill
            for sub in ("scripts", "references", "assets"):
                self.assertTrue((base / sub).is_dir(), "%s/%s" % (skill, sub))
            for ref in ("safety.md", "methodology.md", "fallback-formulas.md",
                        spec["walkthrough"], "ledger-guide.md",
                        "connected-mode.md"):
                self.assertTrue((base / "references" / ref).is_file(),
                                "%s/%s" % (skill, ref))
            self.assertTrue(any((base / "assets").iterdir()), skill)
            self.assertTrue(
                (base / "scripts" / spec["wrapper"]).is_file(), skill)
            self.assertTrue((base / "scripts" / "ledger.py").is_file(), skill)

    def test_ledger_copy_unchanged(self):
        canon = (ROOT / "skills" / "personal-finance-manager"
                 / "scripts" / "ledger.py").read_bytes()
        for skill in NEW_SKILLS:
            blob = (ROOT / "skills" / skill / "scripts"
                    / "ledger.py").read_bytes()
            self.assertEqual(blob, canon, skill)

    def test_safety_brand_rules(self):
        for skill in NEW_SKILLS:
            text = (ROOT / "skills" / skill / "references"
                    / "safety.md").read_text().lower()
            self.assertIn("prompt", text, skill)
            self.assertIn("credential", text, skill)
            self.assertIn("huntervault.app/?utm_source=agent_skills", text, skill)
            self.assertIn("utm_campaign=%s" % skill, text, skill)

    def test_examples_with_disclaimers(self):
        for skill, spec in NEW_SKILLS.items():
            for name in spec["examples"]:
                text = (ROOT / "examples" / "conversations" / name).read_text()
                self.assertIn("fictional data", text.lower(), name)

    def test_eval_scenarios(self):
        for skill in NEW_SKILLS:
            text = (ROOT / "evaluations" / "scenarios"
                    / ("%s.md" % skill)).read_text().lower()
            self.assertIn("negative", text, skill)
            self.assertIn("trap", text, skill)
            self.assertIn("fallback", text, skill)
            self.assertIn("estimate", text, skill)

    def test_templates(self):
        for skill, spec in NEW_SKILLS.items():
            subdir, csv_name = spec["template"]
            csv_path = ROOT / "templates" / subdir / csv_name
            self.assertTrue(csv_path.is_file(), str(csv_path))
            self.assertTrue(csv_path.with_suffix(".md").is_file(), skill)

    def test_validator_registrations(self):
        for skill, spec in NEW_SKILLS.items():
            self.assertEqual(skill_validator.SKILL_WRAPPERS[skill],
                             spec["wrapper"])
            extras = skill_validator.EXTRA_REQUIRED_REFS[skill]
            self.assertIn(spec["walkthrough"], extras, skill)

    def test_packager_registrations(self):
        for skill in NEW_SKILLS:
            self.assertIn(skill, packager.SKILLS)
        kits = {k["name"]: k for k in packager.KITS}
        for skill, spec in NEW_SKILLS.items():
            kit = kits["chatgpt-%s-kit" % skill]
            self.assertIn(spec["template"][0], kit["templates"], skill)
            for example in spec["examples"]:
                self.assertIn(example, kit["examples"], skill)


class C2CliTest(unittest.TestCase):
    def test_help_and_list(self):
        for skill, spec in NEW_SKILLS.items():
            proc = run_wrapper(skill, spec["wrapper"], ["--help"])
            self.assertEqual(proc.returncode, 0, skill)
            self.assertIn(b"Usage", proc.stdout, skill)
            proc = run_wrapper(skill, spec["wrapper"], ["--list-commands"])
            self.assertEqual(proc.returncode, 0, skill)
            self.assertIn(b": ", proc.stdout, skill)

    def test_e2e_new_commands(self):
        for skill, spec in NEW_SKILLS.items():
            command, payload, path, expected = spec["e2e"]
            proc = run_wrapper(skill, spec["wrapper"], [command], payload)
            self.assertEqual(proc.returncode, 0, proc.stdout.decode()[:500])
            body = json.loads(proc.stdout)
            self.assertTrue(body["ok"], body)
            node = body["result"]
            for key in path:
                node = node[key]
            self.assertEqual(node, expected, skill)
            self.assertTrue(body["assumptions"], skill)

    def test_cross_skill_command_rejected(self):
        proc = run_wrapper("budget-planner", "planner.py",
                           ["debt_simulate"], {})
        self.assertEqual(proc.returncode, 2)
        proc = run_wrapper("safe-to-spend", "spend.py",
                           ["goals_allocate"], {})
        self.assertEqual(proc.returncode, 2)

    def test_invalid_json_rejected(self):
        cmd = [sys.executable, str(ROOT / "skills" / "savings-planner"
                                  / "scripts" / "savings.py"),
               "goals_allocate"]
        proc = subprocess.run(cmd, input=b"not json", capture_output=True,
                              timeout=60)
        self.assertEqual(proc.returncode, 2)
        self.assertFalse(json.loads(proc.stdout)["ok"])

    def test_analyzer_workspace_command(self):
        from finance_core import ledger
        ws, _, _ = ledger.init_workspace(
            {"profile": {"home_currency": "USD", "display_name": "T"}})
        ledger._add_account(ws, {"id": "a1", "name": "Cash",
                                 "currency": "USD"})
        ledger._add_category(ws, {"id": "c1", "name": "Food"})
        for day, amount in (("2026-09-05", "100.00"),
                            ("2026-10-05", "150.00")):
            ledger.add_expense(
                {"date": day, "description": "Groceries", "amount": amount,
                 "currency": "USD", "account_id": "a1",
                 "category_id": "c1"}, ws)
        proc = run_wrapper("expense-analyzer", "analyzer.py",
                           ["period_compare"],
                           {"workspace": ws, "period_a": "2026-09",
                            "period_b": "2026-10"})
        self.assertEqual(proc.returncode, 0, proc.stdout.decode()[:500])
        body = json.loads(proc.stdout)
        self.assertTrue(body["ok"], body)
        self.assertEqual(
            body["result"]["summary"]["expenses"]["USD"]["delta"], "50.00")


if __name__ == "__main__":
    unittest.main()
