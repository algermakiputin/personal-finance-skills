"""Unit tests for finance_core (stdlib unittest only)."""

import os
import sys
import unittest
from decimal import Decimal

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "packages", "finance-core"))

from finance_core import budget, debt
from finance_core.__main__ import run_request
from finance_core.debt import monthly_interest
from finance_core.money import (
    CurrencyMismatchError,
    RoundingConfig,
    ValidationError,
    parse_amount,
    quantize,
)


class TestMoney(unittest.TestCase):
    def test_parse_amount_strings_and_ints(self):
        self.assertEqual(parse_amount("1234.56", name="x"), Decimal("1234.56"))
        self.assertEqual(parse_amount(10, name="x"), Decimal(10))
        self.assertEqual(parse_amount("  5.00 ", name="x"), Decimal("5.00"))

    def test_float_and_bool_rejected(self):
        with self.assertRaises(ValidationError):
            parse_amount(1.5, name="x")
        with self.assertRaises(ValidationError):
            parse_amount(True, name="x")

    def test_invalid_and_negative(self):
        with self.assertRaises(ValidationError):
            parse_amount("abc", name="x")
        with self.assertRaises(ValidationError):
            parse_amount("", name="x")
        with self.assertRaises(ValidationError):
            parse_amount("-5", name="x")
        with self.assertRaises(ValidationError):
            parse_amount("NaN", name="x")
        # Explicit opt-in allows negatives.
        self.assertEqual(
            parse_amount("-5", name="x", allow_negative=True), Decimal("-5")
        )

    def test_precision_no_float_dust(self):
        # 0.1 + 0.2 must be exact in Decimal.
        total = parse_amount("0.1", name="a") + parse_amount("0.2", name="b")
        self.assertEqual(total, Decimal("0.3"))

    def test_rounding_modes(self):
        self.assertEqual(
            quantize(Decimal("2.5"), RoundingConfig("HALF_UP", 0)), Decimal("3")
        )
        self.assertEqual(
            quantize(Decimal("2.5"), RoundingConfig("HALF_EVEN", 0)), Decimal("2")
        )
        self.assertEqual(
            quantize(Decimal("2.9"), RoundingConfig("DOWN", 0)), Decimal("2")
        )
        self.assertEqual(
            quantize(Decimal("2.1"), RoundingConfig("UP", 0)), Decimal("3")
        )

    def test_rounding_config_validation(self):
        with self.assertRaises(ValidationError):
            RoundingConfig("BOGUS", 2)
        with self.assertRaises(ValidationError):
            RoundingConfig("HALF_UP", 9)
        with self.assertRaises(ValidationError):
            RoundingConfig.from_mapping({"mode": "HALF_UP", "places": "2"})

    def test_currency_guard(self):
        with self.assertRaises(CurrencyMismatchError):
            budget.cash_flow(
                {
                    "income": [{"amount": "100", "currency": "USD"}],
                    "expenses": [{"amount": "10", "currency": "EUR"}],
                }
            )
        # Consistent per-item codes are fine.
        out = budget.cash_flow(
            {
                "income": [{"amount": "100", "currency": "EUR"}],
                "expenses": [{"amount": "10", "currency": "EUR"}],
            }
        )
        self.assertEqual(out["currency"], "EUR")


class TestNormalization(unittest.TestCase):
    def test_frequencies(self):
        out = budget.normalize_entries(
            [
                {"label": "w", "amount": "1200", "frequency": "weekly"},
                {"label": "m", "amount": "100", "frequency": "monthly"},
                {"label": "a", "amount": "1200", "frequency": "annual"},
            ]
        )
        by_label = {i["label"]: i["monthly"] for i in out["items"]}
        self.assertEqual(by_label["w"], "5200.00")  # 1200*52/12
        self.assertEqual(by_label["m"], "100.00")
        self.assertEqual(by_label["a"], "100.00")
        self.assertEqual(out["total"], "5400.00")

    def test_unknown_frequency_rejected(self):
        with self.assertRaises(ValidationError):
            budget.normalize_entries([{"amount": "5", "frequency": "fortnightly"}])

    def test_missing_amount_rejected(self):
        with self.assertRaises(ValidationError):
            budget.normalize_entries([{"label": "x"}])

    def test_empty_list_totals_zero(self):
        out = budget.normalize_entries([])
        self.assertEqual(out["total"], "0.00")
        self.assertEqual(out["items"], [])


class TestBudgetFunctions(unittest.TestCase):
    def test_cash_flow(self):
        out = budget.cash_flow(
            {"income": [{"amount": "5000"}], "expenses": [{"amount": "1800"}]}
        )
        self.assertEqual(out["cash_flow"], "3200.00")

    def test_savings_rate(self):
        out = budget.savings_rate(
            {"income": [{"amount": "4000"}], "savings": "800"}
        )
        self.assertEqual(out["savings_rate"], "0.20")

    def test_savings_rate_zero_income_null(self):
        out = budget.savings_rate({"income": [], "savings": "100"})
        self.assertIsNone(out["savings_rate"])

    def test_dti(self):
        out = budget.debt_to_income(
            {"income": [{"amount": "6000"}], "debt_payments": [{"amount": "1500"}]}
        )
        self.assertEqual(out["dti"], "0.25")

    def test_dti_zero_income_null(self):
        out = budget.debt_to_income({"income": [], "debt_payments": [{"amount": "5"}]})
        self.assertIsNone(out["dti"])

    def test_emergency_coverage(self):
        out = budget.emergency_coverage(
            {
                "emergency_savings": "9000",
                "essential_expenses": [{"amount": "3000"}],
            }
        )
        self.assertEqual(out["coverage_months"], "3.00")

    def test_emergency_zero_essentials_null(self):
        out = budget.emergency_coverage(
            {"emergency_savings": "100", "essential_expenses": []}
        )
        self.assertIsNone(out["coverage_months"])

    def test_allocation_50_30_20(self):
        out = budget.budget_allocation(
            {"take_home_pay": "5000", "method": "fifty_thirty_twenty"}
        )
        self.assertEqual(
            out["buckets"], {"needs": "2500.00", "wants": "1500.00", "savings": "1000.00"}
        )

    def test_allocation_50_30_20_rounding_absorbed(self):
        out = budget.budget_allocation(
            {"take_home_pay": "100", "method": "fifty_thirty_twenty"}
        )
        total = sum(Decimal(v) for v in out["buckets"].values())
        self.assertEqual(total, Decimal("100.00"))

    def test_allocation_zero_based(self):
        out = budget.budget_allocation(
            {
                "take_home_pay": "3000",
                "method": "zero_based",
                "plan": [
                    {"label": "rent", "amount": "1500"},
                    {"label": "food", "amount": "1000"},
                ],
            }
        )
        self.assertEqual(out["buckets"]["_unassigned"], "500.00")

    def test_allocation_pay_yourself_first(self):
        out = budget.budget_allocation(
            {
                "take_home_pay": "3000",
                "method": "pay_yourself_first",
                "savings_target": "600",
            }
        )
        self.assertEqual(out["buckets"]["spendable"], "2400.00")
        with self.assertRaises(ValidationError):
            budget.budget_allocation(
                {
                    "take_home_pay": "3000",
                    "method": "pay_yourself_first",
                    "savings_target": "9999",
                }
            )

    def test_allocation_unknown_method(self):
        with self.assertRaises(ValidationError):
            budget.budget_allocation({"take_home_pay": "1", "method": "yolo"})

    def test_safe_to_spend(self):
        out = budget.safe_to_spend(
            {
                "income": [{"amount": "4000"}],
                "committed_expenses": [{"amount": "2500"}],
                "savings_target": "500",
            }
        )
        self.assertEqual(out["safe_to_spend"], "1000.00")
        self.assertFalse(out["over_budget"])

    def test_safe_to_spend_over_budget_floors(self):
        out = budget.safe_to_spend(
            {
                "income": [{"amount": "1000"}],
                "committed_expenses": [{"amount": "900"}],
                "savings_target": "500",
            }
        )
        self.assertEqual(out["safe_to_spend"], "0.00")
        self.assertTrue(out["over_budget"])

    def test_savings_timeline(self):
        out = budget.savings_timeline(
            {"goal": "1000", "current": "100", "monthly_contribution": "300"}
        )
        self.assertEqual(out["months"], 3)  # 900/300 exact

    def test_savings_timeline_rounds_up(self):
        out = budget.savings_timeline(
            {"goal": "1000", "current": "0", "monthly_contribution": "300"}
        )
        self.assertEqual(out["months"], 4)

    def test_savings_timeline_goal_met_and_stalled(self):
        out = budget.savings_timeline(
            {"goal": "100", "current": "150", "monthly_contribution": "0"}
        )
        self.assertEqual(out["months"], 0)
        out = budget.savings_timeline(
            {"goal": "100", "current": "0", "monthly_contribution": "0"}
        )
        self.assertIsNone(out["months"])


class TestDebt(unittest.TestCase):
    def _debts(self):
        return [
            {"label": "card", "balance": "1000", "apr": "0.24", "minimum_payment": "50"},
            {"label": "loan", "balance": "5000", "apr": "0.06", "minimum_payment": "100"},
        ]

    def test_monthly_interest_formula(self):
        self.assertEqual(
            monthly_interest(Decimal("1000"), Decimal("0.12"), RoundingConfig()),
            Decimal("10.00"),
        )

    def test_single_debt_pays_off(self):
        sim = debt.simulate(
            {
                "debts": [
                    {"label": "only", "balance": "1000", "apr": "0.12",
                     "minimum_payment": "200"}
                ],
                "strategy": "avalanche",
            }
        )
        self.assertEqual(sim["status"], "paid_off")
        self.assertGreater(sim["months"], 0)
        # Final payment clears the balance exactly.
        last = sim["schedule"][-1]
        self.assertEqual(last["remaining"]["only"], "0.00")

    def test_zero_interest(self):
        sim = debt.simulate(
            {
                "debts": [
                    {"label": "z", "balance": "500", "apr": "0",
                     "minimum_payment": "100"}
                ],
                "strategy": "snowball",
            }
        )
        self.assertEqual(sim["status"], "paid_off")
        self.assertEqual(sim["months"], 5)
        self.assertEqual(sim["total_interest"], "0.00")

    def test_snowball_targets_smallest_first(self):
        sim = debt.simulate({"debts": self._debts(), "strategy": "snowball",
                             "extra_payment": "200"})
        self.assertEqual(sim["status"], "paid_off")
        self.assertEqual(sim["payoff_order"][0], "card")

    def test_avalanche_targets_highest_apr_first(self):
        sim = debt.simulate({"debts": self._debts(), "strategy": "avalanche",
                             "extra_payment": "200"})
        self.assertEqual(sim["status"], "paid_off")
        self.assertEqual(sim["payoff_order"][0], "card")

    def test_avalanche_beats_snowball_on_interest(self):
        # Divergent fixture: small balance has LOW apr, so strategies differ.
        debts = [
            {"label": "small-low", "balance": "2000", "apr": "0.05",
             "minimum_payment": "50"},
            {"label": "big-high", "balance": "8000", "apr": "0.25",
             "minimum_payment": "200"},
        ]
        cmp = debt.compare_strategies({"debts": debts, "extra_payment": "300"})
        self.assertEqual(cmp["snowball"]["payoff_order"][0], "small-low")
        self.assertEqual(cmp["avalanche"]["payoff_order"][0], "big-high")
        self.assertEqual(cmp["lower_interest_strategy"], "avalanche")
        self.assertLess(
            Decimal(cmp["avalanche"]["total_interest"]),
            Decimal(cmp["snowball"]["total_interest"]),
        )

    def test_non_amortizing_single_debt(self):
        sim = debt.simulate(
            {
                "debts": [
                    {"label": "trap", "balance": "10000", "apr": "0.24",
                     "minimum_payment": "50"}
                ],
                "strategy": "avalanche",
            }
        )
        self.assertEqual(sim["status"], "non_amortizing")
        self.assertIn("failure_reason", sim)

    def test_insufficient_budget_flagged(self):
        # Minimum exactly equals first-month interest -> never amortizes.
        sim = debt.simulate(
            {
                "debts": [
                    {"label": "edge", "balance": "1200", "apr": "0.12",
                     "minimum_payment": "12"}
                ],
                "strategy": "snowball",
            }
        )
        self.assertEqual(sim["status"], "non_amortizing")

    def test_apr_percent_object_accepted(self):
        sim = debt.simulate(
            {
                "debts": [
                    {"label": "p", "balance": "1000",
                     "apr": {"value": "12", "percent": True},
                     "minimum_payment": "200"}
                ],
                "strategy": "avalanche",
            }
        )
        self.assertEqual(sim["status"], "paid_off")

    def test_bare_percent_apr_rejected(self):
        with self.assertRaises(ValidationError):
            debt.simulate(
                {
                    "debts": [
                        {"label": "p", "balance": "1000", "apr": "19.99",
                         "minimum_payment": "200"}
                    ],
                    "strategy": "avalanche",
                }
            )

    def test_promo_apr(self):
        with_promo = debt.simulate(
            {
                "debts": [
                    {"label": "p", "balance": "1200", "apr": "0.24",
                     "minimum_payment": "100", "promo_apr": "0",
                     "promo_months": 6}
                ],
                "strategy": "avalanche",
            }
        )
        without = debt.simulate(
            {
                "debts": [
                    {"label": "p", "balance": "1200", "apr": "0.24",
                     "minimum_payment": "100"}
                ],
                "strategy": "avalanche",
            }
        )
        self.assertEqual(with_promo["status"], "paid_off")
        self.assertLess(
            Decimal(with_promo["total_interest"]), Decimal(without["total_interest"])
        )

    def test_promo_requires_both_fields(self):
        with self.assertRaises(ValidationError):
            debt.simulate(
                {
                    "debts": [
                        {"label": "p", "balance": "100", "apr": "0.1",
                         "minimum_payment": "10", "promo_apr": "0"}
                    ],
                    "strategy": "snowball",
                }
            )

    def test_duplicate_labels_rejected(self):
        with self.assertRaises(ValidationError):
            debt.simulate(
                {
                    "debts": [
                        {"label": "dup", "balance": "100", "apr": "0.1",
                         "minimum_payment": "10"},
                        {"label": "dup", "balance": "200", "apr": "0.1",
                         "minimum_payment": "10"},
                    ],
                    "strategy": "snowball",
                }
            )

    def test_empty_and_zero_balance_rejected(self):
        with self.assertRaises(ValidationError):
            debt.simulate({"debts": [], "strategy": "snowball"})
        with self.assertRaises(ValidationError):
            debt.simulate(
                {"debts": [{"label": "z", "balance": "0", "apr": "0.1",
                            "minimum_payment": "10"}],
                 "strategy": "snowball"}
            )

    def test_unknown_strategy_rejected(self):
        with self.assertRaises(ValidationError):
            debt.simulate(
                {"debts": self._debts()[:1], "strategy": "random"}
            )

    def test_rollover_invariant_constant_budget(self):
        sim = debt.simulate({"debts": self._debts(), "strategy": "snowball",
                             "extra_payment": "100"})
        totals = [Decimal(m["month_total"]) for m in sim["schedule"]]
        # All months except possibly the last pay the full budget.
        for t in totals[:-1]:
            self.assertEqual(t, Decimal(sim["monthly_budget"]))
        self.assertLessEqual(totals[-1], Decimal(sim["monthly_budget"]))

    def test_currency_mismatch_rejected(self):
        bad = self._debts()
        bad[0]["currency"] = "USD"
        bad[1]["currency"] = "JPY"
        with self.assertRaises(CurrencyMismatchError):
            debt.simulate({"debts": bad, "strategy": "snowball"})


class TestCLI(unittest.TestCase):
    def test_run_request_ok(self):
        resp = run_request(
            {"command": "cash_flow", "income": [{"amount": "10"}],
             "expenses": [{"amount": "4"}]}
        )
        self.assertTrue(resp["ok"])
        self.assertEqual(resp["result"]["cash_flow"], "6.00")
        self.assertIn("assumptions", resp)

    def test_run_request_unknown_command(self):
        resp = run_request({"command": "teleport"})
        self.assertFalse(resp["ok"])
        self.assertEqual(resp["error"], "validation_error")

    def test_run_request_validation_error_shape(self):
        resp = run_request({"command": "cash_flow", "income": [{"amount": "x"}],
                            "expenses": []})
        self.assertFalse(resp["ok"])
        self.assertEqual(resp["error"], "validation_error")

    def test_run_request_currency_mismatch_shape(self):
        resp = run_request(
            {"command": "cash_flow",
             "income": [{"amount": "1", "currency": "USD"}],
             "expenses": [{"amount": "1", "currency": "EUR"}]}
        )
        self.assertFalse(resp["ok"])
        self.assertEqual(resp["error"], "currency_mismatch")

    def test_run_request_non_object(self):
        resp = run_request("nope")
        self.assertFalse(resp["ok"])


if __name__ == "__main__":
    unittest.main()
