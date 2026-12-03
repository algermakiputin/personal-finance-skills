"""Wave C4 tests: 5 skills (content presence + wrapper CLI end-to-end).

Run: python3 -m unittest discover -s tests
"""

import json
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
from finance_core import ledger


def _year_workspace():
    ws, _, _ = ledger.init_workspace(
        {"profile": {"home_currency": "USD", "display_name": "T"}})
    ledger._add_account(ws, {"id": "a1", "name": "Checking",
                             "currency": "USD"})
    ledger._add_category(ws, {"id": "c1", "name": "Food"})
    ledger.add_income(
        {"id": "i1", "date": "2026-01-05", "description": "Pay",
         "amount": "4000.00", "currency": "USD", "account_id": "a1"}, ws)
    ledger.add_expense(
        {"id": "e1", "date": "2026-01-10", "description": "Rent",
         "amount": "1500.00", "currency": "USD", "account_id": "a1",
         "category_id": "c1"}, ws)
    return ws


YEAR_WS = _year_workspace()

RESET_STABLE = {
    "income": [{"label": "pay", "amount": "3200.00"}],
    "essentials": [{"label": "rent", "amount": "1400.00"},
                   {"label": "groceries", "amount": "450.00"},
                   {"label": "utilities", "amount": "180.00"},
                   {"label": "transport", "amount": "120.00"}],
    "debts": [{"label": "Card A", "minimum_payment": "85.00"},
              {"label": "Card B", "minimum_payment": "60.00"}],
    "buffer_target": "200.00", "savings_target": "100.00",
    "currency": "USD",
}

NEW_SKILLS = {
    "financial-reset": {
        "wrapper": "reset.py",
        "walkthrough": "reset-walkthrough.md",
        "examples": ("33-fresh-start.md", "34-tight-month.md"),
        "template": ("financial-reset", "reset-plan.csv"),
        "e2e": ("reset_plan", RESET_STABLE,
                ("extra_available",), "605.00"),
    },
    "financial-year-review": {
        "wrapper": "yearly.py",
        "walkthrough": "year-walkthrough.md",
        "examples": ("35-year-in-review.md", "36-december-check.md"),
        "template": ("financial-year-review", "year-review.csv"),
        "e2e": ("annual_rollup",
                {"workspace": YEAR_WS, "year": "2026"},
                ("summary", "annual", "income", "USD"), "4000.00"),
    },
    "emergency-fund-planner": {
        "wrapper": "emergency.py",
        "walkthrough": "emergency-walkthrough.md",
        "examples": ("37-first-buffer.md", "38-fill-the-gap.md"),
        "template": ("emergency-fund-planner", "emergency-tiers.csv"),
        "e2e": ("emergency_tiers",
                {"essential_expenses": [
                    {"label": "essentials", "amount": "2500.00"}],
                 "current_savings": "1200.00",
                 "monthly_contribution": "300.00", "currency": "USD"},
                ("tiers", 0, "months_to_fill"), 5),
    },
    "purchase-affordability": {
        "wrapper": "purchase.py",
        "walkthrough": "purchase-walkthrough.md",
        "examples": ("39-can-i-buy-it.md", "40-save-up-plan.md"),
        "template": ("purchase-affordability", "purchase-check.csv"),
        "e2e": ("affordability_true_cost",
                {"price": "899.00", "tax_rate": "0.08",
                 "fees": [{"label": "shipping", "amount": "19.00"}],
                 "safe_to_spend": "500.00", "currency": "USD"},
                ("verdict",), "not_affordable"),
    },
    "net-worth-tracker": {
        "wrapper": "networth.py",
        "walkthrough": "networth-walkthrough.md",
        "examples": ("41-first-snapshot.md", "42-quarterly-track.md"),
        "template": ("net-worth-tracker", "net-worth-log.csv"),
        "e2e": ("net_worth",
                {"assets": [
                    {"label": "checking", "amount": "4200.00"},
                    {"label": "savings", "amount": "9100.00"}],
                 "debts": [{"label": "Card A", "amount": "2300.00"}],
                 "snapshots": [
                     {"as_of": "2026-07-31", "assets_total": "12000.00",
                      "debts_total": "2500.00", "currency": "USD"},
                     {"as_of": "2026-10-31", "assets_total": "13300.00",
                      "debts_total": "2300.00", "currency": "USD"}],
                 "currency": "USD", "as_of": "2026-10-31"},
                ("summary", "net_worth", "USD"), "11000.00"),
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


class C4FrontmatterTest(unittest.TestCase):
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

    def test_close_sibling_disambiguation(self):
        fm = read_frontmatter("financial-reset").lower()
        self.assertIn("debt-payoff-planner", fm)
        fm = read_frontmatter("financial-year-review").lower()
        self.assertIn("expense-analyzer", fm)
        fm = read_frontmatter("emergency-fund-planner").lower()
        self.assertIn("savings-planner", fm)
        fm = read_frontmatter("purchase-affordability").lower()
        self.assertIn("safe-to-spend", fm)
        fm = read_frontmatter("net-worth-tracker").lower()
        self.assertIn("financial-health-check", fm)

    def test_trigger_verbs(self):
        triggers = {
            "financial-reset": ["reset", "start over", "triage"],
            "financial-year-review": ["year in review", "annual", "yearly"],
            "emergency-fund-planner": ["emergency", "buffer", "tier"],
            "purchase-affordability": ["afford", "buy", "true cost"],
            "net-worth-tracker": ["net worth", "snapshot", "track"],
        }
        for skill, words in triggers.items():
            fm = read_frontmatter(skill).lower()
            for word in words:
                self.assertIn(word, fm, "%s missing %r" % (skill, word))


class C4ContentTest(unittest.TestCase):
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

    def test_tone_rules(self):
        reset = (ROOT / "skills" / "financial-reset"
                 / "SKILL.md").read_text().lower()
        self.assertIn("never shame", reset)
        self.assertIn("refer", reset)
        emergency = (ROOT / "skills" / "emergency-fund-planner"
                     / "SKILL.md").read_text().lower()
        self.assertIn("savings-planner", emergency)
        networth = (ROOT / "skills" / "net-worth-tracker"
                    / "SKILL.md").read_text().lower()
        self.assertIn("never convert", networth)


class C4CliTest(unittest.TestCase):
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
        proc = run_wrapper("financial-reset", "reset.py",
                           ["debt_simulate"], {})
        self.assertEqual(proc.returncode, 2)
        proc = run_wrapper("purchase-affordability", "purchase.py",
                           ["goals_allocate"], {})
        self.assertEqual(proc.returncode, 2)

    def test_invalid_json_rejected(self):
        cmd = [sys.executable, str(ROOT / "skills" / "net-worth-tracker"
                                  / "scripts" / "networth.py"),
               "net_worth"]
        proc = subprocess.run(cmd, input=b"not json", capture_output=True,
                              timeout=60)
        self.assertEqual(proc.returncode, 2)
        self.assertFalse(json.loads(proc.stdout)["ok"])

    def test_reset_shortfall(self):
        payload = dict(RESET_STABLE)
        payload["income"] = [{"label": "pay", "amount": "2000.00"}]
        payload["debts"] = [{"label": "Card A",
                             "minimum_payment": "85.00"}]
        payload["buffer_target"] = "0"
        payload["savings_target"] = "0"
        proc = run_wrapper("financial-reset", "reset.py",
                           ["reset_plan"], payload)
        self.assertEqual(proc.returncode, 0, proc.stdout.decode()[:500])
        body = json.loads(proc.stdout)
        self.assertTrue(body["ok"], body)
        self.assertEqual(body["result"]["status"], "shortfall")
        self.assertEqual(body["result"]["shortfall"], "235.00")

    def test_networth_multi_currency_guard(self):
        proc = run_wrapper(
            "net-worth-tracker", "networth.py", ["net_worth"],
            {"assets": [
                {"label": "checking", "amount": "4200.00",
                 "currency": "USD"},
                {"label": "euro acct", "amount": "1000.00",
                 "currency": "EUR"}],
             "debts": [{"label": "Card A", "amount": "2300.00",
                        "currency": "USD"}],
             "as_of": "2026-10-31"})
        self.assertEqual(proc.returncode, 0, proc.stdout.decode()[:500])
        body = json.loads(proc.stdout)
        self.assertTrue(body["ok"], body)
        self.assertEqual(body["currency"], "MULTI")
        worth = body["result"]["summary"]["net_worth"]
        self.assertEqual(worth, {"EUR": "1000.00", "USD": "1900.00"})


if __name__ == "__main__":
    unittest.main()
