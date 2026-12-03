"""Wave C1 tests: new engine functions, spreadsheet provider, CLI commands.

Run: python3 -m unittest discover -s tests
"""

import os
import sys
import tempfile
import unittest
from decimal import Decimal

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "packages", "finance-core"))

from finance_core import budget, debt, ledger, providers
from finance_core.__main__ import COMMANDS, run_request
from finance_core.money import CurrencyMismatchError, ValidationError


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


class BudgetEnvelopesTest(unittest.TestCase):
    def test_carry_reset_cap(self):
        out = budget.budget_envelopes({
            "envelopes": [
                {"label": "Food", "planned": "500", "spent": "120",
                 "rollover": "carry"},
                {"label": "Fun", "planned": "200", "spent": "50"},
                {"label": "Buffer", "planned": "300", "spent": "100",
                 "rollover": "cap", "cap": "50"},
            ]})
        by_label = {e["label"]: e for e in out["envelopes"]}
        self.assertEqual(by_label["Food"]["rollover_amount"], "380.00")
        self.assertEqual(by_label["Food"]["next_planned"], "880.00")
        self.assertEqual(by_label["Fun"]["rollover_rule"], "reset")
        self.assertEqual(by_label["Fun"]["rollover_amount"], "0.00")
        self.assertEqual(by_label["Buffer"]["rollover_amount"], "50.00")
        self.assertEqual(by_label["Buffer"]["next_planned"], "350.00")
        self.assertEqual(out["status"], "balanced")
        self.assertTrue(out["assumptions"])

    def test_overspent_flagged(self):
        out = budget.budget_envelopes({
            "envelopes": [{"label": "Fun", "planned": "200", "spent": "250",
                           "rollover": "carry"}]})
        self.assertEqual(out["status"], "overspent")
        self.assertEqual(out["overspent"], ["Fun"])
        line = out["envelopes"][0]
        self.assertEqual(line["status"], "overspent")
        self.assertEqual(line["remaining"], "-50.00")
        self.assertEqual(line["rollover_amount"], "0.00")

    def test_exact_spend(self):
        out = budget.budget_envelopes({
            "envelopes": [{"label": "X", "planned": "100", "spent": "100",
                           "rollover": "carry"}]})
        self.assertEqual(out["envelopes"][0]["status"], "exact")
        self.assertEqual(out["status"], "balanced")

    def test_rejections(self):
        with self.assertRaises(ValidationError):
            budget.budget_envelopes({"envelopes": []})
        with self.assertRaises(ValidationError):
            budget.budget_envelopes({"envelopes": [
                {"label": "A", "planned": "1"},
                {"label": "A", "planned": "2"}]})
        with self.assertRaises(ValidationError):
            budget.budget_envelopes({"envelopes": [
                {"label": "A", "planned": "1", "rollover": "yolo"}]})
        with self.assertRaises(ValidationError):
            budget.budget_envelopes({"envelopes": [
                {"label": "A", "planned": "10", "spent": "1",
                 "rollover": "cap"}]})
        with self.assertRaises(ValidationError):
            budget.budget_envelopes({"envelopes": [
                {"label": "A", "planned": "10", "cap": "5"}]})
        with self.assertRaises(ValidationError):
            budget.budget_envelopes({"envelopes": [{"planned": "1"}]})
        with self.assertRaises(ValidationError):
            budget.budget_envelopes({"envelopes": [{"label": "A"}]})
        with self.assertRaises(ValidationError):
            budget.budget_envelopes({"envelopes": [{"label": "A", "planned": "1"}],
                                     "rollover_default": "nope"})

    def test_currency_guard(self):
        with self.assertRaises(CurrencyMismatchError):
            budget.budget_envelopes({"envelopes": [
                {"label": "A", "planned": "1", "currency": "USD"},
                {"label": "B", "planned": "1", "currency": "EUR"}]})


class AffordabilityTest(unittest.TestCase):
    def test_direct_affordable(self):
        out = budget.affordability_true_cost({
            "price": "100", "tax_rate": "0.0825",
            "fees": [{"label": "ship", "amount": "5"},
                     {"label": "fee", "amount": "2.50"}],
            "safe_to_spend": "200"})
        self.assertEqual(out["tax"], "8.25")
        self.assertEqual(out["fees_total"], "7.50")
        self.assertEqual(out["true_cost"], "115.75")
        self.assertTrue(out["affordable"])
        self.assertEqual(out["verdict"], "affordable")
        self.assertEqual(out["shortfall"], "0.00")
        self.assertEqual(out["safe_source"], "direct")
        self.assertIsNone(out["over_budget"])

    def test_direct_not_affordable(self):
        out = budget.affordability_true_cost({
            "price": "100", "tax_amount": "8.25",
            "fees": [{"amount": "7.50"}], "safe_to_spend": "100"})
        self.assertFalse(out["affordable"])
        self.assertEqual(out["verdict"], "not_affordable")
        self.assertEqual(out["shortfall"], "15.75")

    def test_derived_safe_to_spend(self):
        out = budget.affordability_true_cost({
            "price": "500",
            "income": [{"amount": "4000"}],
            "committed_expenses": [{"amount": "2500"}],
            "savings_target": "500",
            "upcoming_bills": [{"label": "rent", "amount": "200"}]})
        self.assertEqual(out["safe_source"], "derived")
        self.assertEqual(out["safe_to_spend"], "800.00")
        self.assertFalse(out["over_budget"])
        self.assertTrue(out["affordable"])

    def test_rejections(self):
        with self.assertRaises(ValidationError):
            budget.affordability_true_cost({
                "price": "10", "tax_rate": "0.1", "tax_amount": "1",
                "safe_to_spend": "99"})
        with self.assertRaises(ValidationError):
            budget.affordability_true_cost({
                "price": "10", "tax_rate": "8.25", "safe_to_spend": "99"})
        with self.assertRaises(ValidationError):
            budget.affordability_true_cost({
                "price": "10", "safe_to_spend": "5",
                "income": [{"amount": "50"}]})
        with self.assertRaises(ValidationError):
            budget.affordability_true_cost({"price": "10"})
        with self.assertRaises(ValidationError):
            budget.affordability_true_cost({})


class HealthBundleTest(unittest.TestCase):
    def test_bands(self):
        out = budget.health_bundle({
            "income": [{"amount": "5000"}], "savings": "1000",
            "debt_payments": [{"amount": "1000"}],
            "emergency_savings": "18000",
            "essential_expenses": [{"amount": "3000"}]})
        self.assertEqual(out["savings_rate"], "0.20")
        self.assertEqual(out["savings_band"], "strong")
        self.assertEqual(out["dti"], "0.20")
        self.assertEqual(out["dti_band"], "low")
        self.assertEqual(out["coverage_months"], "6.00")
        self.assertEqual(out["coverage_band"], "resilient")
        self.assertIn("savings_rate", out["band_guide"])

    def test_lower_bands(self):
        out = budget.health_bundle({
            "income": [{"amount": "5000"}], "savings": "100",
            "debt_payments": [{"amount": "2000"}],
            "emergency_savings": "500",
            "essential_expenses": [{"amount": "3000"}]})
        self.assertEqual(out["savings_band"], "foundations")
        self.assertEqual(out["dti_band"], "high")
        self.assertEqual(out["coverage_band"], "building")

    def test_unknown_ratios(self):
        out = budget.health_bundle({
            "income": [], "savings": "0", "debt_payments": [],
            "emergency_savings": "0", "essential_expenses": []})
        self.assertIsNone(out["savings_rate"])
        self.assertEqual(out["savings_band"], "unknown")
        self.assertEqual(out["dti_band"], "unknown")
        self.assertEqual(out["coverage_band"], "unknown")

    def test_mixed_currency_refused(self):
        with self.assertRaises(CurrencyMismatchError):
            budget.health_bundle({
                "income": [{"amount": "1", "currency": "USD"}],
                "savings": "0", "debt_payments": [],
                "emergency_savings": "0",
                "essential_expenses": [{"amount": "1", "currency": "EUR"}]})


class ResetPlanTest(unittest.TestCase):
    def _payload(self, **kw):
        base = {
            "income": [{"amount": "3000"}],
            "essentials": [{"amount": "1800"}],
            "debts": [{"label": "Card", "minimum_payment": "100"}],
            "buffer_target": "200", "savings_target": "300",
        }
        base.update(kw)
        return base

    def test_stable(self):
        out = debt.reset_plan(self._payload())
        self.assertEqual(out["status"], "stable")
        self.assertEqual(out["committed_total"], "1900.00")
        self.assertEqual(out["buffer_funded"], "200.00")
        self.assertEqual(out["savings_funded"], "300.00")
        self.assertEqual(out["extra_available"], "600.00")
        self.assertEqual(out["shortfall"], "0.00")
        self.assertEqual(len(out["steps"]), 5)
        self.assertEqual(out["steps"][0]["step"], 1)

    def test_tight(self):
        out = debt.reset_plan(self._payload(
            income=[{"amount": "2000"}], buffer_target="100",
            savings_target="0"))
        self.assertEqual(out["status"], "tight")
        self.assertEqual(out["extra_available"], "0.00")

    def test_shortfall(self):
        out = debt.reset_plan(self._payload(income=[{"amount": "1000"}]))
        self.assertEqual(out["status"], "shortfall")
        self.assertEqual(out["shortfall"], "900.00")
        self.assertEqual(out["buffer_funded"], "0.00")
        self.assertEqual(len(out["steps"]), 6)

    def test_rejections(self):
        with self.assertRaises(ValidationError):
            debt.reset_plan(self._payload(debts=[{"label": "X"}]))
        with self.assertRaises(ValidationError):
            debt.reset_plan(self._payload(debts="nope"))
        with self.assertRaises(ValidationError):
            debt.reset_plan("nope")


class HouseholdSplitTest(unittest.TestCase):
    def test_equal(self):
        out = budget.household_split({
            "members": [{"name": "A"}, {"name": "B"}],
            "expenses": [{"label": "rent", "amount": "100"}]})
        self.assertEqual(
            [s["owes"] for s in out["breakdown"][0]["shares"]],
            ["50.00", "50.00"])

    def test_equal_dust_sums_exact(self):
        out = budget.household_split({
            "members": [{"name": "A"}, {"name": "B"}, {"name": "C"}],
            "expenses": [{"label": "bill", "amount": "100"}]})
        owes = [s["owes"] for s in out["breakdown"][0]["shares"]]
        self.assertEqual(owes, ["33.33", "33.33", "33.34"])
        self.assertEqual(sum(Decimal(v) for v in owes), Decimal("100.00"))

    def test_proportional(self):
        out = budget.household_split({
            "members": [{"name": "A", "income": "3000"},
                        {"name": "B", "income": "1000"}],
            "method": "proportional",
            "expenses": [{"label": "rent", "amount": "100"}]})
        owes = [s["owes"] for s in out["breakdown"][0]["shares"]]
        self.assertEqual(owes, ["75.00", "25.00"])

    def test_shares_and_custom(self):
        out = budget.household_split({
            "members": [{"name": "A"}, {"name": "B"}],
            "expenses": [
                {"label": "s", "amount": "100", "method": "shares",
                 "shares": ["3", "1"]},
                {"label": "c", "amount": "100", "method": "custom",
                 "amounts": ["60", "40"]},
            ]})
        self.assertEqual(
            [s["owes"] for s in out["breakdown"][0]["shares"]],
            ["75.00", "25.00"])
        self.assertEqual(out["totals"][0]["owes"], "135.00")
        self.assertEqual(out["totals"][1]["owes"], "65.00")

    def test_rejections(self):
        base = {"members": [{"name": "A"}, {"name": "B"}]}
        with self.assertRaises(ValidationError):
            budget.household_split({**base, "method": "vibes",
                                    "expenses": [{"label": "x", "amount": "1"}]})
        with self.assertRaises(ValidationError):
            budget.household_split({
                "members": [{"name": "A"}, {"name": "A"}],
                "expenses": [{"label": "x", "amount": "1"}]})
        with self.assertRaises(ValidationError):
            budget.household_split({
                "members": [{"name": "A"}, {"name": "B"}],
                "method": "proportional",
                "expenses": [{"label": "x", "amount": "1"}]})
        with self.assertRaises(ValidationError):
            budget.household_split({
                "members": [{"name": "A"}],
                "expenses": [{"label": "x", "amount": "100",
                              "method": "custom", "amounts": ["99"]}]})
        with self.assertRaises(ValidationError):
            budget.household_split({**base, "expenses": []})
        with self.assertRaises(ValidationError):
            budget.household_split({"members": [], "expenses": [
                {"label": "x", "amount": "1"}]})


class GoalsAllocateTest(unittest.TestCase):
    def _payload(self, available="500"):
        return {
            "available": available,
            "goals": [
                {"label": "A", "target": "1000", "current": "800",
                 "priority": 1, "minimum": "100"},
                {"label": "B", "target": "500", "current": "0",
                 "priority": 2, "minimum": "50"},
            ],
        }

    def test_partial_priority_order(self):
        out = budget.goals_allocate(self._payload())
        self.assertEqual(out["status"], "partial")
        alloc = {a["label"]: a for a in out["allocations"]}
        self.assertEqual(alloc["A"]["allocated"], "200.00")
        self.assertTrue(alloc["A"]["fully_funded"])
        self.assertEqual(alloc["B"]["allocated"], "300.00")
        self.assertEqual(out["unallocated"], "0.00")
        self.assertEqual([a["label"] for a in out["allocations"]],
                         ["A", "B"])

    def test_funded(self):
        out = budget.goals_allocate(self._payload("1000"))
        self.assertEqual(out["status"], "funded")
        self.assertEqual(out["unallocated"], "300.00")

    def test_underfunded(self):
        out = budget.goals_allocate(self._payload("50"))
        self.assertEqual(out["status"], "underfunded")
        alloc = {a["label"]: a for a in out["allocations"]}
        self.assertEqual(alloc["A"]["allocated"], "50.00")
        self.assertEqual(alloc["B"]["allocated"], "0.00")

    def test_minimum_capped_at_need(self):
        out = budget.goals_allocate({
            "available": "1000",
            "goals": [{"label": "A", "target": "200", "current": "150",
                       "minimum": "500"}]})
        self.assertEqual(out["allocations"][0]["allocated"], "50.00")
        self.assertEqual(out["status"], "funded")

    def test_overfunded_flag(self):
        out = budget.goals_allocate({
            "available": "10",
            "goals": [{"label": "A", "target": "100", "current": "150"}]})
        self.assertTrue(out["allocations"][0]["overfunded"])
        self.assertEqual(out["allocations"][0]["allocated"], "0.00")

    def test_rejections(self):
        with self.assertRaises(ValidationError):
            budget.goals_allocate({"available": "1", "goals": []})
        with self.assertRaises(ValidationError):
            budget.goals_allocate({"available": "1", "goals": [
                {"label": "A", "target": "1"},
                {"label": "A", "target": "2"}]})
        with self.assertRaises(ValidationError):
            budget.goals_allocate({"available": "1", "goals": [
                {"label": "A", "target": "1", "priority": -1}]})
        with self.assertRaises(ValidationError):
            budget.goals_allocate({"goals": [{"label": "A", "target": "1"}]})


class EmergencyTiersTest(unittest.TestCase):
    def test_tiers_and_timelines(self):
        out = budget.emergency_tiers({
            "essential_expenses": [{"amount": "3000"}],
            "current_savings": "5000", "monthly_contribution": "1000"})
        tiers = {t["tier"]: t for t in out["tiers"]}
        self.assertEqual(tiers["starter"]["target"], "3000.00")
        self.assertEqual(tiers["covered"]["target"], "9000.00")
        self.assertEqual(tiers["resilient"]["target"], "18000.00")
        self.assertEqual(tiers["starter"]["months_to_fill"], 0)
        self.assertEqual(tiers["covered"]["months_to_fill"], 4)
        self.assertEqual(tiers["resilient"]["months_to_fill"], 13)
        self.assertEqual(out["current_tier"], "starter")
        self.assertEqual(out["next_tier"], "covered")
        self.assertEqual(out["status"], "on_track")

    def test_stalled(self):
        out = budget.emergency_tiers({
            "essential_expenses": [{"amount": "1000"}],
            "current_savings": "0", "monthly_contribution": "0"})
        tiers = {t["tier"]: t for t in out["tiers"]}
        self.assertIsNone(tiers["covered"]["months_to_fill"])
        self.assertEqual(out["status"], "stalled")

    def test_resilient(self):
        out = budget.emergency_tiers({
            "essential_expenses": [{"amount": "1000"}],
            "current_savings": "20000", "monthly_contribution": "0"})
        self.assertEqual(out["status"], "resilient")
        self.assertEqual(out["current_tier"], "resilient")
        self.assertIsNone(out["next_tier"])

    def test_no_target(self):
        out = budget.emergency_tiers({"essential_expenses": []})
        self.assertEqual(out["status"], "no_target")
        self.assertEqual(out["tiers"][0]["target"], "0.00")


class SafeToSpendBillsTest(unittest.TestCase):
    def test_bills_reserved(self):
        out = budget.safe_to_spend({
            "income": [{"amount": "4000"}],
            "committed_expenses": [{"amount": "2500"}],
            "savings_target": "500",
            "upcoming_bills": [{"label": "rent", "amount": "200"},
                               {"label": "power", "amount": "60"}]})
        self.assertEqual(out["upcoming_bills_total"], "260.00")
        self.assertEqual(out["safe_to_spend"], "740.00")
        self.assertFalse(out["over_budget"])
        self.assertEqual(len(out["bills"]), 2)

    def test_bills_can_tip_over_budget(self):
        out = budget.safe_to_spend({
            "income": [{"amount": "1000"}],
            "committed_expenses": [{"amount": "900"}],
            "upcoming_bills": [{"amount": "500"}]})
        self.assertEqual(out["safe_to_spend"], "0.00")
        self.assertTrue(out["over_budget"])

    def test_back_compat_without_bills(self):
        out = budget.safe_to_spend({
            "income": [{"amount": "4000"}],
            "committed_expenses": [{"amount": "2500"}],
            "savings_target": "500"})
        self.assertEqual(out["safe_to_spend"], "1000.00")
        self.assertEqual(out["upcoming_bills_total"], "0.00")
        self.assertEqual(out["bills"], [])


def _recurring_ws():
    ws = _ws()
    for day in ("2026-08-01", "2026-09-01", "2026-10-01", "2026-11-01"):
        _expense(ws, description="Gym membership", amount="30.00", date=day)
    return ws


class RecurringDetectTest(unittest.TestCase):
    def test_monthly_subscription_found(self):
        out = ledger.recurring_detect(_recurring_ws(), {})
        self.assertEqual(out["recurring_count"], 1)
        hit = out["candidates"][0]
        self.assertTrue(hit["recurring"])
        self.assertEqual(hit["frequency_guess"], "monthly")
        self.assertEqual(hit["median_interval_days"], 31)
        self.assertEqual(hit["next_expected"], "2026-12-02")
        self.assertTrue(hit["amount_stable"])
        self.assertTrue(out["assumptions"])

    def test_variable_amounts_still_recurring(self):
        ws = _ws()
        for day, amount in (("2026-08-01", "28.00"), ("2026-09-01", "35.00"),
                            ("2026-10-01", "31.00"), ("2026-11-01", "29.00")):
            _expense(ws, description="Power bill", amount=amount, date=day)
        out = ledger.recurring_detect(ws, {})
        hit = out["candidates"][0]
        self.assertTrue(hit["recurring"])
        self.assertFalse(hit["amount_stable"])

    def test_irregular_not_recurring(self):
        ws = _ws()
        for day in ("2026-01-01", "2026-02-01", "2026-11-01"):
            _expense(ws, description="Random shop", amount="10.00", date=day)
        out = ledger.recurring_detect(ws, {})
        self.assertEqual(out["recurring_count"], 0)
        self.assertIn("regular", out["candidates"][0]["reason"])

    def test_min_occurrences_gate(self):
        ws = _ws()
        for day in ("2026-10-01", "2026-11-01"):
            _expense(ws, description="Duo", amount="5.00", date=day)
        out = ledger.recurring_detect(ws, {})
        self.assertEqual(out["recurring_count"], 0)
        self.assertIn("need 3", out["candidates"][0]["reason"])
        out = ledger.recurring_detect(ws, {"min_occurrences": 2})
        self.assertEqual(out["recurring_count"], 1)

    def test_transfers_excluded_by_default(self):
        ws = _ws()
        for day in ("2026-09-01", "2026-10-01", "2026-11-01"):
            ledger.add_transfer(
                {"date": day, "description": "Sweep", "amount": "40",
                 "currency": "USD", "from_account_id": "a1",
                 "to_account_id": "a2"}, ws)
        self.assertEqual(ledger.recurring_detect(ws, {})["groups_seen"], 0)
        out = ledger.recurring_detect(ws, {"types": ["transfer"]})
        self.assertEqual(out["recurring_count"], 1)

    def test_rejections(self):
        with self.assertRaises(ValidationError):
            ledger.recurring_detect(_ws(), {"min_occurrences": 1})
        with self.assertRaises(ValidationError):
            ledger.recurring_detect(_ws(), {"types": ["lottery"]})
        with self.assertRaises(ValidationError):
            ledger.recurring_detect(_ws(), {"types": []})


class ReviewCadenceTest(unittest.TestCase):
    def _history_ws(self, dates):
        ws = _ws()
        ws["history"] = [
            {"revision": i + 1, "at": "%sT10:00:00+00:00" % day,
             "operation": "ledger_add_expense", "summary": "x"}
            for i, day in enumerate(dates)]
        ws["revision"] = len(dates)
        return ws

    def test_getting_started(self):
        out = ledger.review_cadence(_ws(), {"as_of": "2026-11-25"})
        self.assertEqual(out["status"], "getting_started")
        self.assertIsNone(out["days_since_activity"])
        self.assertNotIn("streak", " ".join(out["notes"]).lower())

    def test_active_steady_resting(self):
        ws = self._history_ws(["2026-11-20"])
        self.assertEqual(
            ledger.review_cadence(ws, {"as_of": "2026-11-25"})["status"],
            "active")
        self.assertEqual(
            ledger.review_cadence(ws, {"as_of": "2026-12-05"})["status"],
            "steady")
        resting = ledger.review_cadence(ws, {"as_of": "2027-01-01"})
        self.assertEqual(resting["status"], "resting")
        self.assertEqual(resting["days_since_activity"], 42)
        for note in resting["notes"]:
            lowered = note.lower()
            self.assertNotIn("fail", lowered)
            self.assertNotIn("streak", lowered)

    def test_windows_and_truncation_flag(self):
        ws = self._history_ws(["2026-11-24", "2026-11-01", "2026-09-01"])
        out = ledger.review_cadence(ws, {"as_of": "2026-11-25"})
        self.assertEqual(out["operations_last_7d"], 1)
        self.assertEqual(out["operations_last_30d"], 2)
        self.assertEqual(out["operations_by_type"],
                         {"ledger_add_expense": 3})
        ws["history"] = ws["history"] * 20  # 60 entries
        out = ledger.review_cadence(ws, {"as_of": "2026-11-25"})
        self.assertTrue(out["history_may_be_truncated"])


class AnnualRollupTest(unittest.TestCase):
    def _year_ws(self):
        ws = _ws()
        ledger.add_income(
            {"date": "2026-01-15", "description": "Pay", "amount": "2000",
             "currency": "USD", "account_id": "a1"}, ws)
        _expense(ws, amount="500", date="2026-01-20")
        _expense(ws, amount="300", date="2026-03-10")
        return ws

    def test_rollup_sums(self):
        out = ledger.annual_rollup(self._year_ws(), {"year": "2026"})
        self.assertEqual(len(out["months"]), 12)
        self.assertEqual(out["annual"]["income"], {"USD": "2000.00"})
        self.assertEqual(out["annual"]["expenses"], {"USD": "800.00"})
        self.assertEqual(out["annual"]["savings_rate"], {"USD": "0.6000"})
        self.assertEqual(out["annual"]["counts"],
                         {"income": 1, "expenses": 2, "transfers": 0})
        self.assertEqual(out["months"][0]["period"], "2026-01")
        self.assertEqual(out["by_category"][0]["total"], "800.00")
        # Annual figures agree with the twelve composed months.
        total = sum(Decimal(m["income"].get("USD", "0")) for m in out["months"])
        self.assertEqual(total, Decimal("2000.00"))

    def test_empty_year(self):
        out = ledger.annual_rollup(_ws(), {"year": "2026"})
        self.assertEqual(out["annual"]["income"], {})
        self.assertEqual(out["annual"]["savings_rate"], {})

    def test_bad_year_rejected(self):
        for bad in ("26", "2026-01", "1800", "2200", 2026):
            with self.assertRaises(ValidationError):
                ledger.annual_rollup(_ws(), {"year": bad})


class NetWorthTest(unittest.TestCase):
    def test_workspace_mode(self):
        ws = _ws()
        ledger.add_income(
            {"date": "2026-11-01", "description": "Pay", "amount": "200",
             "currency": "USD", "account_id": "a1"}, ws)
        _expense(ws)
        ws["debts"].append({"id": "d1", "name": "Card", "currency": "USD",
                            "balance": "500.00"})
        out = ledger.net_worth(ws, {"as_of": "2026-11-30"})
        self.assertEqual(out["assets"], {"USD": "287.50"})
        self.assertEqual(out["liabilities"], {"USD": "500.00"})
        self.assertEqual(out["net_worth"], {"USD": "-212.50"})
        self.assertEqual(out["currency"], "USD")

    def test_overdrawn_account_is_liability(self):
        ws = _ws()
        _expense(ws, amount="1000")
        out = ledger.net_worth(ws, {"as_of": "2026-11-30"})
        self.assertEqual(out["assets"], {"USD": "0.00"})
        self.assertEqual(out["liabilities"], {"USD": "900.00"})

    def test_pure_multi_currency(self):
        out = ledger.net_worth(None, {
            "assets": [{"label": "Cash", "amount": "100", "currency": "USD"},
                       {"label": "Euro", "amount": "50", "currency": "EUR"}],
            "debts": [],
            "as_of": "2026-11-30"})
        self.assertEqual(out["currency"], "MULTI")
        self.assertEqual(out["assets"], {"EUR": "50.00", "USD": "100.00"})
        self.assertEqual(out["net_worth"], {"EUR": "50.00", "USD": "100.00"})

    def test_declared_currency_enforced(self):
        with self.assertRaises(CurrencyMismatchError):
            ledger.net_worth(None, {
                "assets": [{"label": "A", "amount": "1", "currency": "EUR"}],
                "debts": [], "currency": "USD"})

    def test_multi_needs_codes(self):
        with self.assertRaises(ValidationError):
            ledger.net_worth(None, {
                "assets": [{"label": "A", "amount": "1", "currency": "USD"},
                           {"label": "B", "amount": "1"},
                           {"label": "C", "amount": "1", "currency": "EUR"}],
                "debts": []})

    def test_snapshot_deltas(self):
        out = ledger.net_worth(None, {
            "assets": [{"label": "A", "amount": "1000", "currency": "USD"}],
            "debts": [{"label": "D", "amount": "500", "currency": "USD"}],
            "snapshots": [
                {"as_of": "2026-01-01", "assets_total": "800",
                 "debts_total": "400", "currency": "USD"},
                {"as_of": "2026-06-01", "assets_total": "1000",
                 "debts_total": "400", "currency": "USD"},
            ],
            "as_of": "2026-11-30"})
        self.assertEqual(len(out["deltas"]), 2)
        first, second = out["deltas"]
        self.assertEqual(first["change"], "200.00")
        self.assertEqual(first["change_pct"], "0.50")
        self.assertEqual(second["change"], "-100.00")
        self.assertEqual(second["change_pct"], "-0.17")

    def test_zero_base_pct_null(self):
        out = ledger.net_worth(None, {
            "assets": [{"label": "A", "amount": "100", "currency": "USD"}],
            "debts": [],
            "snapshots": [{"as_of": "2026-01-01", "assets_total": "0",
                           "debts_total": "0", "currency": "USD"}],
            "as_of": "2026-11-30"})
        self.assertIsNone(out["deltas"][0]["change_pct"])

    def test_needs_source(self):
        with self.assertRaises(ValidationError):
            ledger.net_worth(None, {})


class PeriodCompareTest(unittest.TestCase):
    def _compare_ws(self):
        ws = _ws()
        ledger._add_category(ws, {"id": "c2", "name": "Tiny"})
        ledger._add_category(ws, {"id": "c3", "name": "New"})
        ledger._add_category(ws, {"id": "c4", "name": "Gone"})
        ledger.add_income(
            {"date": "2026-01-15", "description": "Pay", "amount": "2000",
             "currency": "USD", "account_id": "a1"}, ws)
        ledger.add_income(
            {"date": "2026-02-15", "description": "Pay", "amount": "2200",
             "currency": "USD", "account_id": "a1"}, ws)
        _expense(ws, amount="300", date="2026-01-20")
        _expense(ws, amount="500", date="2026-02-20")
        _expense(ws, amount="1.00", date="2026-01-21", category_id="c2")
        _expense(ws, amount="1.50", date="2026-02-21", category_id="c2")
        _expense(ws, amount="100", date="2026-02-22", category_id="c3")
        _expense(ws, amount="100", date="2026-01-22", category_id="c4")
        return ws

    def test_deltas_and_flags(self):
        out = ledger.period_compare(
            self._compare_ws(),
            {"period_a": "2026-01", "period_b": "2026-02"})
        self.assertEqual(out["income"]["USD"]["delta"], "200.00")
        self.assertEqual(out["income"]["USD"]["pct"], "0.10")
        flags = {(c["label"], c["currency"]): c["flag"]
                 for c in out["categories"]}
        self.assertEqual(flags[("Food", "USD")], "spike")
        self.assertEqual(flags[("New", "USD")], "new")
        self.assertEqual(flags[("Gone", "USD")], "gone")
        self.assertIsNone(flags[("Tiny", "USD")])  # under min_delta
        self.assertEqual(
            sorted(o["label"] for o in out["outliers"]),
            ["Food", "Gone", "New"])

    def test_drop_and_zero_base(self):
        ws = _ws()
        _expense(ws, amount="400", date="2026-01-05")
        _expense(ws, amount="100", date="2026-02-05")
        out = ledger.period_compare(
            ws, {"period_a": "2026-01", "period_b": "2026-02"})
        food = [c for c in out["categories"] if c["label"] == "Food"][0]
        self.assertEqual(food["flag"], "drop")
        self.assertEqual(food["pct"], "-0.75")
        self.assertIsNone(out["income"].get("USD", {}).get("pct") or None)

    def test_same_period_rejected(self):
        with self.assertRaises(ValidationError):
            ledger.period_compare(
                _ws(), {"period_a": "2026-01", "period_b": "2026-01"})
        with self.assertRaises(ValidationError):
            ledger.period_compare(
                _ws(), {"period_a": "nope", "period_b": "2026-01"})


class SpreadsheetSniffTest(unittest.TestCase):
    def test_sniff_delimiters(self):
        self.assertEqual(providers.sniff_delimiter("a,b\n1,2\n"), (",", True))
        self.assertEqual(providers.sniff_delimiter("a;b\n1;2\n"), (";", True))
        self.assertEqual(providers.sniff_delimiter("a\tb\n1\t2\n"), ("\t", True))
        self.assertEqual(providers.sniff_delimiter("a|b\n1|2\n"), ("|", True))

    def test_sniff_falls_back(self):
        self.assertEqual(providers.sniff_delimiter("lonely\nvalues\n"),
                         (",", False))

    def test_profiles_listed(self):
        names = {p["name"] for p in
                 providers.spreadsheet_profiles()["profiles"]}
        self.assertEqual(names, {"google_sheets", "excel", "generic"})


class SpreadsheetParseTest(unittest.TestCase):
    SHEETS = ("Date,Description,Amount\n"
              "2026-11-01,Coffee,4.50\n"
              "2026-11-02,Bus fare,2.00\n")

    def test_sheets_profile(self):
        table, asm = providers.normalize_spreadsheet_table({
            "csv_text": self.SHEETS, "profile": "google_sheets",
            "defaults": {"currency": "USD"}})
        self.assertEqual(table["dialect"]["delimiter"], ",")
        self.assertTrue(table["dialect"]["header"])
        self.assertEqual(table["mapped_columns"]["date"], "Date")
        self.assertEqual(table["mapped_columns"]["amount"], "Amount")
        row = table["rows"][0]["mapped"]
        self.assertEqual(row["date_iso"], "2026-11-01")
        self.assertEqual(row["amount"], "4.50")
        self.assertEqual(row["currency"], "USD")
        self.assertEqual(table["issue_rows"], 0)
        self.assertTrue(asm)

    def test_excel_semicolon_decimal_comma(self):
        table, _ = providers.normalize_spreadsheet_table({
            "csv_text": "Date;Description;Amount\n25.11.2026;Brot;12,50\n",
            "profile": "excel", "defaults": {"currency": "EUR"}})
        self.assertEqual(table["dialect"]["delimiter"], ";")
        row = table["rows"][0]["mapped"]
        self.assertEqual(row["amount"], "12.50")
        self.assertEqual(row["date_iso"], "2026-11-25")

    def test_explicit_dmy_disambiguates(self):
        table, _ = providers.normalize_spreadsheet_table({
            "csv_text": "Date;Description;Amount\n01.11.2026;Brot;12,50\n",
            "profile": "excel",
            "defaults": {"currency": "EUR", "date_format": "DMY"}})
        self.assertEqual(table["rows"][0]["mapped"]["date_iso"],
                         "2026-11-01")

    def test_mdy_falls_through_to_dmy(self):
        table, _ = providers.normalize_spreadsheet_table({
            "csv_text": "Posted,Details,Out\n13/11/2026,Shop,4.50\n",
            "profile": "excel", "defaults": {"currency": "USD"}})
        self.assertEqual(table["rows"][0]["mapped"]["date_iso"],
                         "2026-11-13")

    def test_headerless_needs_mapping(self):
        with self.assertRaises(ValidationError):
            providers.normalize_spreadsheet_table({
                "csv_text": "2026-11-01,Coffee,4.50\n", "header": False})
        table, _ = providers.normalize_spreadsheet_table({
            "csv_text": "2026-11-01,Coffee,4.50\n", "header": False,
            "mapping": {"date": "column_1", "description": "column_2",
                        "amount": "column_3"},
            "defaults": {"currency": "USD"}})
        self.assertEqual(table["rows"][0]["mapped"]["date_iso"],
                         "2026-11-01")

    def test_row_issues_reported(self):
        table, _ = providers.normalize_spreadsheet_table({
            "csv_text": "Date,Description,Amount\nnot-a-date,X,abc\n",
            "defaults": {"currency": "USD"}})
        self.assertEqual(table["issue_rows"], 1)
        issues = table["rows"][0]["issues"]
        self.assertEqual(len(issues), 2)
        self.assertEqual(table["rows"][0]["mapped"]["amount"], "abc")

    def test_unmapped_columns_kept(self):
        table, _ = providers.normalize_spreadsheet_table({
            "csv_text": "Date,Merchant,Amount,Points\n2026-11-01,X,4.50,7\n",
            "defaults": {"currency": "USD"}})
        self.assertEqual(table["unmapped_columns"], ["Points"])
        self.assertEqual(table["rows"][0]["extra"], {"Points": "7"})

    def test_bom_stripped(self):
        table, _ = providers.normalize_spreadsheet_table({
            "csv_text": "\ufeffDate,Amount\n2026-11-01,4.50\n"})
        self.assertEqual(table["dialect"]["columns"], ["Date", "Amount"])

    def test_rejections(self):
        with self.assertRaises(ValidationError):
            providers.normalize_spreadsheet_table({"csv_text": ""})
        with self.assertRaises(ValidationError):
            providers.normalize_spreadsheet_table(
                {"csv_text": "a\n1\n", "profile": "lotus"})
        with self.assertRaises(ValidationError):
            providers.normalize_spreadsheet_table(
                {"csv_text": "A,A\n1,2\n"})
        with self.assertRaises(ValidationError):
            providers.normalize_spreadsheet_table(
                {"csv_text": "A\n1\n", "mapping": {"bogus": "A"}})
        with self.assertRaises(ValidationError):
            providers.normalize_spreadsheet_table(
                {"csv_text": "A\n1\n",
                 "mapping": {"date": "Missing"}})

    def test_row_cap(self):
        big = "Date,Amount\n" + "2026-11-01,1.00\n" * 20001
        with self.assertRaises(ValidationError):
            providers.normalize_spreadsheet_table({"csv_text": big})


class SpreadsheetBundleTest(unittest.TestCase):
    def test_bundle_combines_and_isolates_failures(self):
        bundle, asm = providers.normalize_spreadsheet_bundle({
            "files": [
                {"name": "jan",
                 "csv_text": "Date,Amount\n2026-01-05,10.00\n"},
                {"name": "bad", "csv_text": ""},
                {"name": "feb",
                 "csv_text": "Date,Amount\n2026-02-05,20.00\n"},
            ],
            "defaults": {"currency": "USD"}})
        self.assertEqual(bundle["succeeded"], 2)
        self.assertEqual(bundle["failed"], 1)
        self.assertEqual(bundle["combined_count"], 2)
        self.assertEqual(
            [r["source"] for r in bundle["combined_rows"]], ["jan", "feb"])
        bad = [f for f in bundle["files"] if f["name"] == "bad"][0]
        self.assertFalse(bad["ok"])
        self.assertIn("message", bad)
        self.assertTrue(asm)

    def test_empty_files_rejected(self):
        with self.assertRaises(ValidationError):
            providers.normalize_spreadsheet_bundle({"files": []})


class SpreadsheetEmitTest(unittest.TestCase):
    def test_guard_and_round_trip(self):
        rows = [{"Date": "2026-11-01", "Description": "=cmd|evil",
                 "Amount": "4.50"}]
        text = providers.emit_spreadsheet_csv(rows)
        self.assertIn("'=cmd|evil", text)
        table, _ = providers.normalize_spreadsheet_table({"csv_text": text})
        self.assertEqual(table["rows"][0]["mapped"]["description"],
                         "=cmd|evil")

    def test_column_order_and_bom(self):
        text = providers.emit_spreadsheet_csv(
            [{"b": "1", "a": "2"}], columns=["a", "b"])
        self.assertTrue(text.startswith("a,b\n"))
        text = providers.emit_spreadsheet_csv([{"a": "1"}], bom=True)
        self.assertTrue(text.startswith("\ufeff"))

    def test_bad_delimiter_rejected(self):
        with self.assertRaises(ValidationError):
            providers.emit_spreadsheet_csv([{"a": "1"}], delimiter=":")


class WaveC1CliTest(unittest.TestCase):
    def _ws(self):
        ws = _recurring_ws()
        _expense(ws, amount="500", date="2026-01-20")
        return ws

    def test_all_new_commands_registered(self):
        for name in ("budget_envelopes", "affordability_true_cost",
                     "health_bundle", "household_split", "goals_allocate",
                     "emergency_tiers", "reset_plan", "recurring_detect",
                     "review_cadence", "annual_rollup", "net_worth",
                     "period_compare", "spreadsheet_parse",
                     "spreadsheet_bundle"):
            self.assertIn(name, COMMANDS, name)

    def test_budget_commands_ok(self):
        cases = [
            ("budget_envelopes",
             {"envelopes": [{"label": "A", "planned": "10"}]}),
            ("affordability_true_cost",
             {"price": "10", "safe_to_spend": "99"}),
            ("health_bundle",
             {"income": [{"amount": "100"}], "savings": "10",
              "debt_payments": [], "emergency_savings": "0",
              "essential_expenses": []}),
            ("household_split",
             {"members": [{"name": "A"}],
              "expenses": [{"label": "x", "amount": "1"}]}),
            ("goals_allocate",
             {"available": "5",
              "goals": [{"label": "G", "target": "10"}]}),
            ("emergency_tiers", {"essential_expenses": [{"amount": "100"}]}),
            ("reset_plan", {"income": [{"amount": "100"}],
                            "essentials": [{"amount": "10"}]}),
        ]
        for command, payload in cases:
            resp = run_request({**payload, "command": command})
            self.assertTrue(resp["ok"], (command, resp))
            self.assertTrue(resp["assumptions"], command)
            self.assertIn("currency", resp, command)

    def test_workspace_commands_ok(self):
        ws = self._ws()
        cases = [
            ("recurring_detect", {}),
            ("review_cadence", {"as_of": "2026-11-25"}),
            ("annual_rollup", {"year": "2026"}),
            ("net_worth", {"as_of": "2026-11-30"}),
            ("period_compare",
             {"period_a": "2026-01", "period_b": "2026-11"}),
        ]
        for command, payload in cases:
            resp = run_request({**payload, "command": command,
                                "workspace": ws})
            self.assertTrue(resp["ok"], (command, resp))
            self.assertTrue(resp["assumptions"], command)
            self.assertIn("summary", resp["result"], command)

    def test_pure_net_worth_and_spreadsheets_ok(self):
        resp = run_request({
            "command": "net_worth",
            "assets": [{"label": "A", "amount": "10", "currency": "USD"}],
            "debts": []})
        self.assertTrue(resp["ok"], resp)
        resp = run_request({
            "command": "spreadsheet_parse",
            "csv_text": "Date,Amount\n2026-11-01,4.50\n",
            "defaults": {"currency": "USD"}})
        self.assertTrue(resp["ok"], resp)
        resp = run_request({
            "command": "spreadsheet_bundle",
            "files": [{"name": "a",
                       "csv_text": "Date,Amount\n2026-11-01,4.50\n"}]})
        self.assertTrue(resp["ok"], resp)

    def test_validation_error_shape(self):
        resp = run_request({"command": "budget_envelopes", "envelopes": []})
        self.assertFalse(resp["ok"])
        self.assertEqual(resp["error"], "validation_error")
        resp = run_request({"command": "spreadsheet_parse", "csv_text": ""})
        self.assertFalse(resp["ok"])
        self.assertEqual(resp["error"], "validation_error")


class WaveC1FileModeTest(unittest.TestCase):
    def test_read_commands_in_file_mode(self):
        ws = _recurring_ws()
        tmp = tempfile.mkdtemp()
        ledger.save_workspace(ws, tmp)
        for command, extra in (
                ("annual_rollup", {"year": "2026"}),
                ("period_compare",
                 {"period_a": "2026-08", "period_b": "2026-11"}),
                ("recurring_detect", {}),
                ("review_cadence", {"as_of": "2026-11-25"}),
                ("net_worth", {"as_of": "2026-11-30"})):
            home, result, asm = ledger.execute(
                command, {"workspace_dir": tmp, **extra})
            self.assertEqual(home, "USD")
            self.assertFalse(result["persisted"])
            self.assertTrue(asm)


if __name__ == "__main__":
    unittest.main()
