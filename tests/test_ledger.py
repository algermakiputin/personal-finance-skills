"""Ledger tests: workspaces, transactions, imports, files, migration.

Run: python3 -m unittest discover -s tests
"""

import csv
import io
import json
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "packages", "finance-core"))

from finance_core import ledger
from finance_core.__main__ import run_request
from finance_core.money import ValidationError


def _ws():
    ws, _, _ = ledger.init_workspace(
        {"profile": {"home_currency": "USD", "display_name": "T"}})
    ledger._add_account(ws, {"id": "a1", "name": "Cash", "currency": "USD",
                             "opening_balance": "100"})
    ledger._add_account(ws, {"id": "a2", "name": "Bank", "currency": "USD"})
    ledger._add_category(ws, {"id": "c1", "name": "Food"})
    return ws


def _expense(ws, **kw):
    params = {"date": "2026-11-05", "description": "Lunch", "amount": "12.50",
              "currency": "USD", "account_id": "a1", "category_id": "c1"}
    params.update(kw)
    return ledger.add_expense(params, ws)


class InitTest(unittest.TestCase):
    def test_init_defaults(self):
        ws, summary, asm = ledger.init_workspace({})
        self.assertEqual(ws["schema_version"], 1)
        self.assertEqual(ws["revision"], 0)
        self.assertEqual(ws["profile"]["home_currency"], "USD")
        self.assertEqual(ledger.validate_workspace(ws), [])
        self.assertTrue(asm)

    def test_init_rejects_bad_currency(self):
        with self.assertRaises(ValidationError):
            ledger.init_workspace({"profile": {"home_currency": "XX"}})


class TransactionTest(unittest.TestCase):
    def test_balances_math(self):
        ws = _ws()
        ledger.add_income(
            {"date": "2026-11-01", "description": "Pay", "amount": "200",
             "currency": "USD", "account_id": "a1"}, ws)
        _expense(ws)
        rows = {r["account_id"]: r["balance"]
                for r in ledger.account_balances(ws)["accounts"]}
        self.assertEqual(rows["a1"], "287.50")  # 100 + 200 - 12.50
        self.assertEqual(rows["a2"], "0.00")

    def test_transfer_moves_not_earns(self):
        ws = _ws()
        ledger.add_transfer(
            {"date": "2026-11-03", "description": "Move", "amount": "40",
             "currency": "USD", "from_account_id": "a1",
             "to_account_id": "a2"}, ws)
        rows = {r["account_id"]: r["balance"]
                for r in ledger.account_balances(ws)["accounts"]}
        self.assertEqual(rows["a1"], "60.00")
        self.assertEqual(rows["a2"], "40.00")
        report = ledger.monthly_report(ws, "2026-11")
        self.assertEqual(report["income"], {})
        self.assertEqual(report["expenses"], {})
        self.assertEqual(report["transfers"], {"USD": "40.00"})

    def test_transfer_same_account_refused(self):
        ws = _ws()
        with self.assertRaises(ValidationError):
            ledger.add_transfer(
                {"date": "2026-11-03", "description": "X", "amount": "1",
                 "currency": "USD", "from_account_id": "a1",
                 "to_account_id": "a1"}, ws)

    def test_unknown_account_refused(self):
        ws = _ws()
        with self.assertRaises(ValidationError):
            _expense(ws, account_id="nope")

    def test_idempotent_replay(self):
        ws = _ws()
        first, dup1 = _expense(ws, id="same")
        second, dup2 = _expense(ws, id="same")
        self.assertFalse(dup1)
        self.assertTrue(dup2)
        self.assertEqual(first["id"], second["id"])
        self.assertEqual(len(ws["transactions"]), 1)

    def test_update_and_not_found(self):
        ws = _ws()
        record, _ = _expense(ws, id="u1")
        updated = ledger.update_transaction(
            {"id": "u1", "fields": {"amount": "20.00"}}, ws)
        self.assertEqual(updated["amount"], "20.00")
        with self.assertRaises(ledger.NotFoundError):
            ledger.update_transaction({"id": "missing", "fields": {}}, ws)
        with self.assertRaises(ValidationError):
            ledger.update_transaction(
                {"id": "u1", "fields": {"bogus": 1}}, ws)

    def test_delete_needs_confirmation(self):
        ws = _ws()
        _expense(ws, id="d1")
        with self.assertRaises(ledger.ConfirmationRequiredError):
            ledger.delete_transaction({"id": "d1"}, ws)
        self.assertEqual(len(ws["transactions"]), 1)
        removed = ledger.delete_transaction({"id": "d1", "confirm": True}, ws)
        self.assertEqual(removed["id"], "d1")
        self.assertEqual(ws["transactions"], [])


class DebtPaymentTest(unittest.TestCase):
    def test_payment_links_once(self):
        ws = _ws()
        ws["debts"].append({"id": "debt1", "name": "Card", "currency": "USD",
                            "balance": "500.00", "apr": "0.24",
                            "minimum_payment": "25.00"})
        record, payment, dup = ledger.record_debt_payment(
            {"debt_id": "debt1", "account_id": "a1", "amount": "100",
             "currency": "USD", "date": "2026-11-10",
             "description": "Card payment"}, ws)
        self.assertFalse(dup)
        self.assertEqual(record["debt_id"], "debt1")
        self.assertEqual(payment["transaction_id"], record["id"])
        self.assertEqual(ws["debts"][0]["balance"], "400.00")
        rows = {r["account_id"]: r["balance"]
                for r in ledger.account_balances(ws)["accounts"]}
        self.assertEqual(rows["a1"], "0.00")  # opening 100 - payment 100
        report = ledger.monthly_report(ws, "2026-11")
        self.assertEqual(report["debt_payments"], {"USD": "100.00"})
        self.assertEqual(report["expenses"], {"USD": "100.00"})

    def test_payment_unknown_debt(self):
        ws = _ws()
        with self.assertRaises(ledger.NotFoundError):
            ledger.record_debt_payment(
                {"debt_id": "x", "account_id": "a1", "amount": "1",
                 "date": "2026-11-10", "description": "Z"}, ws)


class BudgetGoalTest(unittest.TestCase):
    def test_budget_and_report_utilization(self):
        ws = _ws()
        record, dup = ledger.create_budget(
            {"name": "Nov", "period": "2026-11", "currency": "USD",
             "lines": [{"category_id": "c1", "label": "Food",
                        "planned": "100"}]}, ws)
        self.assertFalse(dup)
        _expense(ws, amount="120")
        report = ledger.monthly_report(ws, "2026-11")
        self.assertEqual(report["budgets"][0]["over"], True)
        self.assertEqual(report["budgets"][0]["remaining"], "-20.00")

    def test_goal_contributions(self):
        ws = _ws()
        goal, created = ledger.update_goal(
            {"name": "Buffer", "currency": "USD", "target_amount": "1000"},
            ws)
        self.assertTrue(created)
        goal, _ = ledger.update_goal(
            {"id": goal["id"], "contribution": "250"}, ws)
        self.assertEqual(goal["current_amount"], "250.00")


class ReconcileDuplicatesTest(unittest.TestCase):
    def test_reconcile_matched_and_differs(self):
        ws = _ws()
        _expense(ws)
        out = ledger.reconcile(ws, [
            {"account_id": "a1", "balance": "87.50", "as_of": "2026-11-30"},
            {"account_id": "a2", "balance": "5.00", "as_of": "2026-11-30"},
        ])
        self.assertFalse(out["clean"])
        self.assertEqual(len(out["matched"]), 1)
        self.assertEqual(out["differences"][0]["difference"], "-5.00")

    def test_orphan_detected(self):
        ws = _ws()
        _expense(ws)
        ws["accounts"] = [a for a in ws["accounts"] if a["id"] != "a1"]
        out = ledger.reconcile(ws)
        self.assertFalse(out["clean"])
        self.assertEqual(out["orphan_issues"][0]["field"], "account_id")

    def test_duplicates_grouped(self):
        ws = _ws()
        _expense(ws, id="e1")
        _expense(ws, id="e2")
        _expense(ws, id="e3", amount="99")
        groups = ledger.find_duplicates(ws)["groups"]
        self.assertEqual(len(groups), 1)
        self.assertEqual(sorted(groups[0]["transaction_ids"]), ["e1", "e2"])


class ValidateTest(unittest.TestCase):
    def test_catches_bad_workspace(self):
        ws = _ws()
        ws["transactions"].append({"id": "bad"})
        problems = ledger.validate_workspace(ws)
        self.assertTrue(problems)
        ws2 = {"schema_version": 99}
        self.assertTrue(ledger.validate_workspace(ws2))


class HvImportTest(unittest.TestCase):
    HV = ("Date,Type,Description,Amount,Currency\n"
          "2026-11-01,income,Salary,2000.00,USD\n"
          "2026-11-02,expense,Groceries,-85.25,USD\n")

    def test_hv_layout_detected_and_reviewed(self):
        ws = _ws()
        items, summary = ledger.import_csv_table(
            {"csv_text": self.HV, "defaults": {"account": "Cash"}}, ws)
        self.assertTrue(summary["hunter_vault_layout"])
        self.assertEqual(summary["ready"], 2)
        self.assertEqual(items[0]["type"], "income")
        self.assertEqual(items[1]["amount"], "85.25")
        committed, result = ledger.commit_import({}, ws)
        self.assertEqual(result["committed"], 2)
        self.assertEqual(len(ws["transactions"]), 2)

    def test_missing_account_needs_review(self):
        ws = _ws()
        _, summary = ledger.import_csv_table({"csv_text": self.HV}, ws)
        self.assertEqual(summary["needs_review"], 2)
        _, result = ledger.commit_import({}, ws)
        self.assertEqual(result["committed"], 0)
        self.assertEqual(len(result["skipped"]), 2)

    def test_duplicate_rows_flagged(self):
        ws = _ws()
        ledger.import_csv_table(
            {"csv_text": self.HV, "defaults": {"account": "Cash"}}, ws)
        ledger.commit_import({}, ws)
        _, summary = ledger.import_csv_table(
            {"csv_text": self.HV, "defaults": {"account": "Cash"}}, ws)
        self.assertEqual(summary["duplicates"], 2)

    def test_generic_debit_credit_mapping(self):
        ws = _ws()
        text = ("Posted,Details,Out,In\n"
                "11/03/2026,Coffee shop,4.50,\n"
                "11/04/2026,Paycheck,,900.00\n")
        items, summary = ledger.import_csv_table(
            {"csv_text": text,
             "mapping": {"date": "Posted", "description": "Details",
                         "debit": "Out", "credit": "In"},
             "date_format": "MDY",
             "defaults": {"currency": "USD", "account": "Cash"}}, ws)
        self.assertEqual(summary["ready"], 2)
        self.assertEqual(items[0]["type"], "expense")
        self.assertEqual(items[0]["date"], "2026-11-03")
        self.assertEqual(items[1]["type"], "income")

    def test_bad_mapping_rejected(self):
        ws = _ws()
        with self.assertRaises(ValidationError):
            ledger.import_csv_table({"csv_text": "A,B\n1,2"}, ws)


class FileModeTest(unittest.TestCase):
    def test_round_trip_and_backup(self):
        ws = _ws()
        _expense(ws)
        tmp = tempfile.mkdtemp()
        first = ledger.save_workspace(ws, tmp)
        self.assertTrue(first["saved"])
        self.assertIsNone(first["previous_revision"])
        ws["revision"] = 0
        ledger._touch(ws, "test", "second save")
        second = ledger.save_workspace(ws, tmp, expected_revision=0)
        self.assertEqual(second["previous_revision"], 0)
        backups = os.listdir(os.path.join(tmp, ".backups"))
        self.assertEqual(len(backups), 1)
        reloaded = ledger.load_workspace(tmp)
        self.assertEqual(len(reloaded["transactions"]), 1)
        self.assertEqual(reloaded["transactions"][0]["description"], "Lunch")

    def test_stale_save_refused(self):
        ws = _ws()
        tmp = tempfile.mkdtemp()
        ledger.save_workspace(ws, tmp)
        with self.assertRaises(ledger.StaleWorkspaceError):
            ledger.save_workspace(ws, tmp, expected_revision=99)

    def test_corrupt_manifest_refused(self):
        tmp = tempfile.mkdtemp()
        with open(os.path.join(tmp, "manifest.json"), "w") as handle:
            handle.write("{not json")
        with self.assertRaises(ledger.CorruptWorkspaceError):
            ledger.load_workspace(tmp)

    def test_missing_manifest_refused(self):
        tmp = tempfile.mkdtemp()
        with self.assertRaises(ledger.CorruptWorkspaceError):
            ledger.load_workspace(tmp)

    def test_invalid_workspace_never_saved(self):
        ws = _ws()
        ws["transactions"].append({"id": "bad"})
        tmp = tempfile.mkdtemp()
        with self.assertRaises(ValidationError):
            ledger.save_workspace(ws, tmp)
        self.assertEqual(os.listdir(tmp), [])

    def test_path_escape_refused(self):
        ws = _ws()
        tmp = tempfile.mkdtemp()
        with self.assertRaises(ValidationError):
            ledger._confine(tmp, "..", "evil.json")
        with self.assertRaises(ValidationError):
            ledger.save_report(ws, tmp, "../evil", "x")
        with self.assertRaises(ledger.NotFoundError):
            ledger.load_workspace(os.path.join(tmp, "no-such-dir"))

    def test_save_report(self):
        ws = _ws()
        tmp = tempfile.mkdtemp()
        out = ledger.save_report(ws, tmp, "november", "# R\n")
        self.assertTrue(out["saved"])
        self.assertTrue(os.path.isfile(
            os.path.join(tmp, "reports", "november.md")))


class ModeAndExportTest(unittest.TestCase):
    def test_inline_echoes_with_warning(self):
        ws = _ws()
        home, result, asm = ledger.execute(
            "ledger_add_expense",
            {"workspace": ws, "date": "2026-11-06", "description": "Bus",
             "amount": "3.00", "currency": "USD", "account_id": "a1"})
        self.assertEqual(home, "USD")
        self.assertFalse(result["persisted"])
        self.assertIn("workspace", result)
        self.assertTrue(any("Inline mode" in a for a in asm))

    def test_both_sources_rejected(self):
        with self.assertRaises(ValidationError):
            ledger.execute("ledger_balances",
                           {"workspace": _ws(), "workspace_dir": "/tmp/x"})

    def test_export_csv_matches_hv_layout(self):
        ws = _ws()
        _expense(ws)
        _, result, _ = ledger.execute(
            "ledger_export", {"workspace": ws, "format": "csv"})
        rows = list(csv.reader(io.StringIO(result["summary"]["csv_text"])))
        self.assertEqual(rows[0],
                         ["Date", "Type", "Description", "Amount", "Currency"])
        self.assertEqual(rows[1][3], "-12.50")

    def test_multi_currency_balances(self):
        ws = _ws()
        ledger._add_account(ws, {"id": "e1", "name": "Euro", "currency": "EUR"})
        ledger.add_income(
            {"date": "2026-11-01", "description": "EU pay", "amount": "50",
             "currency": "EUR", "account_id": "e1"}, ws)
        codes = {r["currency"]
                 for r in ledger.account_balances(ws)["accounts"]}
        self.assertEqual(codes, {"USD", "EUR"})


class MigrateTest(unittest.TestCase):
    def test_v0_migrated(self):
        ws, summary = ledger.migrate_bundle({
            "transactions": [
                {"type": "income", "date": "2026-10-01",
                 "description": "Pay", "amount": "100", "currency": "USD"},
                {"type": "nonsense", "date": "bad"},
            ]})
        self.assertEqual(summary, {"from": 0, "to": 1, "moved": 1})
        self.assertEqual(ledger.validate_workspace(ws), [])

    def test_newer_rejected(self):
        with self.assertRaises(ledger.UnsupportedSchemaError):
            ledger.migrate_bundle({"schema_version": 7})


class CliTest(unittest.TestCase):
    def test_cli_delete_needs_confirm(self):
        ws = _ws()
        resp = run_request({"command": "ledger_delete", "workspace": ws,
                            "id": "whatever"})
        self.assertFalse(resp["ok"])
        self.assertEqual(resp["error"], "confirmation_required")

    def test_cli_unknown_command(self):
        resp = run_request({"command": "ledger_nope", "workspace": _ws()})
        self.assertFalse(resp["ok"])


if __name__ == "__main__":
    unittest.main()
