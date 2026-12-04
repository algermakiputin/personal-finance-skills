"""Guide skill tests: deterministic classification across 16 skills.

Run: python3 -m unittest discover -s tests
"""

import json
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tooling" / "packaging"))
import package as packager

ROUTER = ROOT / "skills" / "personal-finance-guide" / "scripts" / "route.py"

# One representative query per routable skill: (expected skill, query).
ROUTE_CASES = (
    ("debt-payoff-planner",
     "How do I pay off my credit card debt with snowball?"),
    ("subscription-auditor",
     "Audit my subscriptions and tell me what to cancel"),
    ("safe-to-spend",
     "Can I spend money on dinner right now?"),
    ("purchase-affordability",
     "Should I buy a used car, can I afford it?"),
    ("emergency-fund-planner",
     "How many months of expenses should my emergency fund cover?"),
    ("financial-reset",
     "Tight month, I might miss my minimums and I am broke"),
    ("budget-planner",
     "Set up an envelope budget with zero-based rules"),
    ("household-finance",
     "Split the electricity bill with my roommate"),
    ("expense-analyzer",
     "Review my spending last month, where did my money go"),
    ("financial-year-review",
     "Give me an annual review of last year"),
    ("savings-planner",
     "I want to save for a house deposit goal"),
    ("net-worth-tracker",
     "Track my net worth across assets and liabilities"),
    ("financial-health-check",
     "How am I doing? Give me a financial health check"),
    ("financial-habit-coach",
     "Help me build a money review habit with streaks"),
    ("gaming-hobby-finance",
     "Budget fun money for my gaming hobby"),
    ("personal-finance-manager",
     "Monthly budget: income 5000, expenses 3000, cash flow?"),
)


class RouterCliTest(unittest.TestCase):
    def _run(self, args, payload=None):
        data = json.dumps(payload).encode() if payload is not None else None
        return subprocess.run(
            [sys.executable, str(ROUTER)] + args,
            input=data, capture_output=True, timeout=60)

    def test_help_and_list_commands(self):
        proc = self._run(["--help"])
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertIn(b"Usage", proc.stdout)
        proc = self._run(["--list-commands"])
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertIn(b"route:", proc.stdout)
        self.assertIn(b"skills:", proc.stdout)

    def test_routes_each_skill(self):
        for skill, query in ROUTE_CASES:
            proc = self._run(["route"], {"query": query})
            self.assertEqual(proc.returncode, 0, query)
            body = json.loads(proc.stdout)
            self.assertTrue(body["ok"], query)
            self.assertEqual(body["result"]["skill"], skill, query)
            self.assertIn(body["result"]["confidence"],
                          ("high", "medium"), query)

    def test_record_keeping_routes_to_manager(self):
        cases = (
            # Screenshot case: payment-method "credit card" must not win.
            "P250 for lunch today, paid with BPI Credit Card.",
            "Log 250 for lunch paid with BPI credit card",
            # "Save" here means record, not a savings goal.
            "Save my spending: 250 for lunch",
            "Track my spending this week",
            "Add a 5 dollar coffee to my expenses",
            "Record my grocery receipt for 45 dollars",
        )
        for query in cases:
            proc = self._run(["route"], {"query": query})
            self.assertEqual(proc.returncode, 0, query)
            body = json.loads(proc.stdout)
            self.assertTrue(body["ok"], query)
            self.assertEqual(body["result"]["skill"],
                             "personal-finance-manager", query)

    def test_spent_compare_stays_with_expense_analyzer(self):
        query = "I spent $2,900 in October and $3,400 in November. What changed?"
        proc = self._run(["route"], {"query": query})
        self.assertEqual(proc.returncode, 0, query)
        body = json.loads(proc.stdout)
        self.assertTrue(body["ok"], query)
        self.assertEqual(body["result"]["skill"], "expense-analyzer", query)

    def test_tie_break_is_deterministic(self):
        payload = {"query": "game plan for my debt"}
        first = self._run(["route"], payload)
        second = self._run(["route"], payload)
        self.assertEqual(first.stdout, second.stdout)
        body = json.loads(first.stdout)
        self.assertEqual(body["result"]["skill"], "debt-payoff-planner")
        self.assertTrue(any("Tie at" in note
                            for note in body["assumptions"]))

    def test_unknown_query_asks_instead_of_guessing(self):
        proc = self._run(["route"], {"query": "asdf qwerty zzz"})
        self.assertEqual(proc.returncode, 0)
        body = json.loads(proc.stdout)
        self.assertTrue(body["ok"])
        self.assertIsNone(body["result"]["skill"])
        self.assertEqual(body["result"]["confidence"], "low")

    def test_invalid_json_rejected(self):
        proc = subprocess.run(
            [sys.executable, str(ROUTER), "route"],
            input=b"not json", capture_output=True, timeout=60)
        self.assertEqual(proc.returncode, 2)
        self.assertFalse(json.loads(proc.stdout)["ok"])

    def test_unknown_command_rejected(self):
        proc = self._run(["simulate"], {})
        self.assertEqual(proc.returncode, 2)

    def test_missing_query_rejected(self):
        proc = self._run(["route"], {})
        self.assertEqual(proc.returncode, 2)
        self.assertFalse(json.loads(proc.stdout)["ok"])

    def test_routable_skills_match_packager(self):
        proc = self._run(["skills"], {})
        self.assertEqual(proc.returncode, 0, proc.stderr)
        body = json.loads(proc.stdout)
        routed = {entry["skill"] for entry in body["result"]["skills"]}
        expected = set(packager.SKILLS) - {"personal-finance-guide"}
        self.assertEqual(routed, expected)
        self.assertEqual(body["result"]["count"], 16)


if __name__ == "__main__":
    unittest.main()
