"""Provider tests: conversation records, MCP parsing, scopes, freshness.

Fixtures below are fictional and mirror hunter-vault-mcp 0.1.0 formats.

Run: python3 -m unittest discover -s tests
"""

import os
import sys
import unittest
from datetime import datetime, timedelta, timezone

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "packages", "finance-core"))

from finance_core import providers
from finance_core.__main__ import run_request
from finance_core.money import ValidationError


class ConversationTest(unittest.TestCase):
    def test_normalizes_and_flags_missing_apr(self):
        records, asm = providers.normalize_conversation_records({
            "accounts": [{"name": "Cash", "currency": "usd",
                          "balance": "100"}],
            "debts": [{"name": "Card", "currency": "USD",
                       "balance": "500"}],
            "transactions": [
                {"type": "expense", "date": "2026-11-05",
                 "description": "Lunch", "amount": "12.50",
                 "currency": "USD", "account": "Cash"}]})
        self.assertEqual(records["accounts"][0]["currency"], "USD")
        self.assertIsNone(records["debts"][0]["apr"])
        self.assertTrue(any("never treat as zero" in a for a in asm))

    def test_unknown_fields_rejected(self):
        with self.assertRaises(ValidationError):
            providers.normalize_conversation_records(
                {"accounts": [{"name": "X", "currency": "USD",
                               "balance": "1", "routing": "123"}]})


class McpParseTest(unittest.TestCase):
    def test_account_summary(self):
        out = providers.normalize_mcp_tool(
            "get_account_summary",
            "- Cash (cash): USD 1,234.56\n"
            "- Bank (bank): USD 9,000.00\n"
            "Total: USD 10,234.56")
        self.assertEqual(len(out["records"]), 2)
        self.assertEqual(out["records"][0]["balance"], "1234.56")
        self.assertEqual(out["unparsed"], [])

    def test_account_summary_empty(self):
        out = providers.normalize_mcp_tool(
            "get_account_summary",
            "No synced accounts found. Turn on cloud sync first.")
        self.assertEqual(out["records"], [])
        self.assertTrue(out["warnings"])

    def test_net_worth(self):
        out = providers.normalize_mcp_tool(
            "get_net_worth",
            "Assets (2 accounts): USD 10,234.56\n"
            "Liabilities (1 debts): USD 500.00\n"
            "Net worth: USD 9,734.56 · EUR 100.00")
        totals = {r["currency"]: r["total"] for r in out["records"]}
        self.assertEqual(totals, {"USD": "9734.56", "EUR": "100.00"})

    def test_spending_summary(self):
        out = providers.normalize_mcp_tool(
            "get_spending_summary",
            "Spending for 2026-11:\n"
            "- Food: USD 320.10 (4 expenses)\n"
            "- Bus: USD 40.00 (1 expense)\n"
            "Total: USD 360.10")
        self.assertEqual(len(out["records"]), 2)
        self.assertEqual(out["records"][1]["count"], 1)

    def test_budget_progress_marks_currency_unknown(self):
        out = providers.normalize_mcp_tool(
            "get_budget_progress",
            "Budget progress for 2026-11:\n"
            "- Food: 120.00 of 100.00 — OVER BUDGET\n"
            "- Fun: 10.00 spent (no budget set)")
        self.assertTrue(out["records"][0]["over_budget"])
        self.assertIsNone(out["records"][0]["currency"])
        self.assertTrue(any("no currency" in w for w in out["warnings"]))

    def test_debt_summary(self):
        out = providers.normalize_mcp_tool(
            "get_debt_summary",
            "- Card X: USD 1,200.00 owed (min 35.00, 24.99% APR)\n"
            "Total owed: USD 1,200.00")
        self.assertEqual(out["records"][0]["apr_percent"], "24.99")
        self.assertEqual(out["records"][0]["minimum_payment"], "35.00")

    def test_goal_progress(self):
        out = providers.normalize_mcp_tool(
            "get_goal_progress",
            "- Buffer: USD 250.00 of 1,000.00 (25%)")
        self.assertEqual(out["records"][0]["percent"], 25)

    def test_upcoming_bills(self):
        out = providers.normalize_mcp_tool(
            "get_upcoming_bills",
            "- Rent: USD 800.00 — paid for 2026-11\n"
            "- Power: USD 60.00 — due in 5 days")
        self.assertTrue(out["records"][0]["paid"])
        self.assertEqual(out["records"][1]["due_in_days"], 5)

    def test_logged_confirmation_keeps_key(self):
        out = providers.normalize_mcp_tool(
            "log_expense",
            'Logged USD 12.50 for "Lunch" in Food from Cash on 2026-11-05 '
            "(entry key 12345678-1234-1234-1234-1234567890ab — reuse it if "
            "you retry). It appears in Hunter Vault at the next sync.")
        self.assertEqual(out["records"][0]["entry_key"],
                         "12345678-1234-1234-1234-1234567890ab")

    def test_truncation_warned(self):
        out = providers.normalize_mcp_tool(
            "get_account_summary",
            "- Cash (cash): USD 1.00\n…and 3 more\nTotal: USD 1.00")
        self.assertTrue(out.get("truncated"))
        self.assertTrue(any("truncated" in w for w in out["warnings"]))

    def test_unparsed_lines_reported(self):
        out = providers.normalize_mcp_tool(
            "get_account_summary", "SOMETHING NEW: ???")
        self.assertEqual(len(out["unparsed"]), 1)
        self.assertTrue(any("did not match" in w for w in out["warnings"]))

    def test_unknown_tool_rejected(self):
        with self.assertRaises(ValidationError):
            providers.normalize_mcp_tool("get_everything", "x")

    def test_cli_normalize(self):
        resp = run_request({"command": "mcp_normalize",
                            "tool": "get_goal_progress",
                            "text": "- B: USD 1.00 of 2.00 (50%)"})
        self.assertTrue(resp["ok"])
        self.assertEqual(resp["result"]["summary"]["records"][0]["kind"],
                         "goal")


class ScopeTest(unittest.TestCase):
    def test_read_allowed_write_denied_on_read_scope(self):
        allow = providers.scope_gate("read", "read_balances")
        deny = providers.scope_gate("read", "write_expense")
        self.assertTrue(allow["allowed"])
        self.assertFalse(deny["allowed"])
        self.assertIn("write", deny["reason"])

    def test_full_scope_allows_writes(self):
        verdict = providers.scope_gate("read write", "write_expense")
        self.assertTrue(verdict["allowed"])

    def test_empty_scope_denies(self):
        verdict = providers.scope_gate("", "read_anything")
        self.assertFalse(verdict["allowed"])


class FreshnessTest(unittest.TestCase):
    def test_sync_off(self):
        verdict = providers.freshness_notes({"cloud_sync_on": False})
        self.assertFalse(verdict["fresh"])

    def test_unknown_sync_time(self):
        verdict = providers.freshness_notes({})
        self.assertFalse(verdict["fresh"])
        self.assertTrue(any("unknown" in w.lower()
                            for w in verdict["warnings"]))

    def test_stale_sync(self):
        old = (datetime.now(timezone.utc) - timedelta(days=5)).isoformat()
        verdict = providers.freshness_notes({"last_sync_at": old})
        self.assertFalse(verdict["fresh"])

    def test_pending_changes_not_fresh(self):
        now = datetime.now(timezone.utc).isoformat()
        verdict = providers.freshness_notes(
            {"last_sync_at": now, "pending_changes": True})
        self.assertFalse(verdict["fresh"])

    def test_fresh_sync(self):
        now = datetime.now(timezone.utc).isoformat()
        verdict = providers.freshness_notes({"last_sync_at": now})
        self.assertTrue(verdict["fresh"])

    def test_bad_timestamp_rejected(self):
        with self.assertRaises(ValidationError):
            providers.freshness_notes({"last_sync_at": "yesterday"})


if __name__ == "__main__":
    unittest.main()
