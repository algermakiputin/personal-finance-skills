"""Budget-side calculations: normalization, cash flow, ratios, allocation.

Formulas (documented in docs/financial-methodology.md):
  monthly(amount, frequency) = amount * periods_per_year / 12
  cash_flow = total_income - total_expenses
  savings_rate = savings / total_income
  DTI = monthly_debt_payments / gross_monthly_income
  emergency_coverage = emergency_savings / monthly_essential_expenses
  safe_to_spend = income - committed - savings_target
  savings_timeline = ceil((goal - current) / monthly_contribution)
"""

from __future__ import annotations

from decimal import Decimal
from typing import Any, Mapping, Sequence

from .money import (
    Assumptions,
    RoundingConfig,
    ValidationError,
    check_currency,
    parse_amount,
    quantize,
    to_str,
)

__all__ = [
    "PERIODS_PER_YEAR",
    "normalize_entries",
    "cash_flow",
    "savings_rate",
    "debt_to_income",
    "emergency_coverage",
    "budget_allocation",
    "safe_to_spend",
    "savings_timeline",
]

PERIODS_PER_YEAR = {
    "weekly": Decimal(52),
    "biweekly": Decimal(26),
    "semi-monthly": Decimal(24),
    "monthly": Decimal(12),
    "quarterly": Decimal(4),
    "annual": Decimal(1),
}


def _require_entries(entries: Any, name: str) -> Sequence[Mapping[str, Any]]:
    if not isinstance(entries, Sequence) or isinstance(entries, (str, bytes)):
        raise ValidationError(f"{name} must be a list of entries.")
    for i, entry in enumerate(entries):
        if not isinstance(entry, Mapping):
            raise ValidationError(f"{name}[{i}] must be an object.")
        if "amount" not in entry:
            raise ValidationError(f"{name}[{i}] is missing required field 'amount'.")
    return entries


def normalize_entries(
    entries: Sequence[Mapping[str, Any]],
    *,
    rounding: RoundingConfig | None = None,
    default_frequency: str = "monthly",
) -> dict:
    """Normalize income/expense entries to monthly Decimal amounts.

    Each entry: {label?, amount, frequency?, currency?}.
    Returns {total, items: [{label, monthly}], currency, assumptions}.
    """
    rounding = rounding or RoundingConfig()
    entries = _require_entries(entries, "entries")
    if default_frequency not in PERIODS_PER_YEAR:
        raise ValidationError(f"Unknown default frequency {default_frequency!r}.")
    currency = check_currency(entries, None)
    assumptions = Assumptions()
    assumptions.add(
        "Normalization: monthly = amount x periods-per-year / 12 "
        "(weekly=52, biweekly=26, semi-monthly=24, monthly=12, "
        "quarterly=4, annual=1)."
    )
    items = []
    total = Decimal(0)
    for i, entry in enumerate(entries):
        label = entry.get("label", f"item_{i}")
        if not isinstance(label, str):
            raise ValidationError(f"entries[{i}].label must be a string.")
        frequency = entry.get("frequency", default_frequency)
        if frequency not in PERIODS_PER_YEAR:
            raise ValidationError(
                f"entries[{i}] has unknown frequency {frequency!r}; "
                f"expected one of {sorted(PERIODS_PER_YEAR)}."
            )
        amount = parse_amount(entry.get("amount"), name=f"entries[{i}].amount")
        monthly = quantize(
            amount * PERIODS_PER_YEAR[frequency] / Decimal(12), rounding
        )
        total += monthly
        items.append({"label": label, "monthly": to_str(monthly)})
    return {
        "total": to_str(quantize(total, rounding)),
        "items": items,
        "currency": currency,
        "assumptions": assumptions.as_list(),
    }


def _normalized_total(entries: Any, name: str, rounding: RoundingConfig) -> Decimal:
    normalized = normalize_entries(
        _require_entries(entries, name), rounding=rounding
    )
    return Decimal(normalized["total"])


def cash_flow(payload: Mapping[str, Any]) -> dict:
    """cash_flow = total_income - total_expenses (both normalized monthly)."""
    if not isinstance(payload, Mapping):
        raise ValidationError("Request must be an object.")
    rounding = RoundingConfig.from_mapping(payload.get("rounding"))
    income = normalize_entries(
        _require_entries(payload.get("income", []), "income"), rounding=rounding
    )
    expenses = normalize_entries(
        _require_entries(payload.get("expenses", []), "expenses"), rounding=rounding
    )
    currency = check_currency(
        [{"currency": income["currency"]}, {"currency": expenses["currency"]}],
        payload.get("currency"),
    )
    flow = quantize(Decimal(income["total"]) - Decimal(expenses["total"]), rounding)
    return {
        "income_total": income["total"],
        "expenses_total": expenses["total"],
        "cash_flow": to_str(flow),
        "currency": currency,
        "assumptions": [
            "Income and expenses normalized to monthly before subtraction.",
            "Positive cash flow is a surplus; negative is a deficit.",
        ],
    }


def savings_rate(payload: Mapping[str, Any]) -> dict:
    """savings_rate = savings / total_income (null when income is 0)."""
    if not isinstance(payload, Mapping):
        raise ValidationError("Request must be an object.")
    rounding = RoundingConfig.from_mapping(payload.get("rounding"))
    income_total = _normalized_total(payload.get("income", []), "income", rounding)
    savings = parse_amount(payload.get("savings"), name="savings")
    currency = check_currency(payload.get("income", []), payload.get("currency"))
    if income_total == 0:
        rate = None
    else:
        rate = to_str(quantize(savings / income_total, rounding))
    return {
        "income_total": to_str(quantize(income_total, rounding)),
        "savings": to_str(quantize(savings, rounding)),
        "savings_rate": rate,
        "currency": currency,
        "assumptions": ["savings_rate = savings / total monthly income."],
    }


def debt_to_income(payload: Mapping[str, Any]) -> dict:
    """DTI = monthly_debt_payments / gross_monthly_income."""
    if not isinstance(payload, Mapping):
        raise ValidationError("Request must be an object.")
    rounding = RoundingConfig.from_mapping(payload.get("rounding"))
    income_total = _normalized_total(payload.get("income", []), "income", rounding)
    payments = _normalized_total(
        payload.get("debt_payments", []), "debt_payments", rounding
    )
    currency = check_currency(
        list(payload.get("income", [])) + list(payload.get("debt_payments", [])),
        payload.get("currency"),
    )
    if income_total == 0:
        dti = None
    else:
        dti = to_str(quantize(payments / income_total, rounding))
    return {
        "income_total": to_str(quantize(income_total, rounding)),
        "debt_payments_total": to_str(quantize(payments, rounding)),
        "dti": dti,
        "currency": currency,
        "assumptions": [
            "DTI = monthly debt payments / gross monthly income (back-end ratio).",
            "Front-end (housing-only) ratio is out of scope.",
        ],
    }


def emergency_coverage(payload: Mapping[str, Any]) -> dict:
    """emergency_coverage_months = savings / monthly essentials."""
    if not isinstance(payload, Mapping):
        raise ValidationError("Request must be an object.")
    rounding = RoundingConfig.from_mapping(payload.get("rounding"))
    savings = parse_amount(payload.get("emergency_savings"), name="emergency_savings")
    essentials = _normalized_total(
        payload.get("essential_expenses", []), "essential_expenses", rounding
    )
    currency = check_currency(
        payload.get("essential_expenses", []), payload.get("currency")
    )
    if essentials == 0:
        months = None
    else:
        months = to_str(quantize(savings / essentials, rounding))
    return {
        "emergency_savings": to_str(quantize(savings, rounding)),
        "monthly_essentials": to_str(quantize(essentials, rounding)),
        "coverage_months": months,
        "currency": currency,
        "assumptions": [
            "coverage = emergency savings / monthly essential expenses.",
            "Common guidance targets 3-6 months; guidance is not advice.",
        ],
    }


def budget_allocation(payload: Mapping[str, Any]) -> dict:
    """Allocate take-home pay by method: fifty_thirty_twenty | zero_based | pay_yourself_first."""
    if not isinstance(payload, Mapping):
        raise ValidationError("Request must be an object.")
    rounding = RoundingConfig.from_mapping(payload.get("rounding"))
    income = parse_amount(payload.get("take_home_pay"), name="take_home_pay")
    method = payload.get("method", "fifty_thirty_twenty")
    currency = check_currency([], payload.get("currency"))
    if method == "fifty_thirty_twenty":
        needs = quantize(income * Decimal("0.50"), rounding)
        wants = quantize(income * Decimal("0.30"), rounding)
        savings = quantize(income - needs - wants, rounding)  # absorb rounding dust
        buckets = {
            "needs": to_str(needs),
            "wants": to_str(wants),
            "savings": to_str(savings),
        }
        notes = ["50/30/20 of take-home pay; savings absorbs rounding remainder."]
    elif method == "zero_based":
        plans = _require_entries(payload.get("plan", []), "plan")
        check_currency(plans, payload.get("currency"))
        buckets, assigned = {}, Decimal(0)
        for i, entry in enumerate(plans):
            label = entry.get("label", f"item_{i}")
            amount = parse_amount(entry.get("amount"), name=f"plan[{i}].amount")
            buckets[label] = to_str(quantize(amount, rounding))
            assigned += amount
        leftover = quantize(income - assigned, rounding)
        buckets["_unassigned"] = to_str(leftover)
        notes = ["Zero-based: income - plan = unassigned; target is 0."]
    elif method == "pay_yourself_first":
        target = parse_amount(payload.get("savings_target"), name="savings_target")
        if target > income:
            raise ValidationError("savings_target exceeds take_home_pay.")
        spendable = quantize(income - target, rounding)
        buckets = {
            "savings": to_str(quantize(target, rounding)),
            "spendable": to_str(spendable),
        }
        notes = ["Pay-yourself-first: savings moved on payday, rest is spendable."]
    else:
        raise ValidationError(
            f"Unknown method {method!r}; expected fifty_thirty_twenty | "
            "zero_based | pay_yourself_first."
        )
    return {
        "take_home_pay": to_str(quantize(income, rounding)),
        "method": method,
        "buckets": buckets,
        "currency": currency,
        "assumptions": notes,
    }


def safe_to_spend(payload: Mapping[str, Any]) -> dict:
    """safe_to_spend = income - committed - savings_target (floored at 0)."""
    if not isinstance(payload, Mapping):
        raise ValidationError("Request must be an object.")
    rounding = RoundingConfig.from_mapping(payload.get("rounding"))
    income_total = _normalized_total(payload.get("income", []), "income", rounding)
    committed = _normalized_total(
        payload.get("committed_expenses", []), "committed_expenses", rounding
    )
    target = parse_amount(payload.get("savings_target", "0"), name="savings_target")
    currency = check_currency(
        list(payload.get("income", [])) + list(payload.get("committed_expenses", [])),
        payload.get("currency"),
    )
    raw = income_total - committed - target
    flagged = raw < 0
    return {
        "income_total": to_str(quantize(income_total, rounding)),
        "committed_total": to_str(quantize(committed, rounding)),
        "savings_target": to_str(quantize(target, rounding)),
        "safe_to_spend": to_str(quantize(max(raw, Decimal(0)), rounding)),
        "over_budget": flagged,
        "currency": currency,
        "assumptions": [
            "safe_to_spend = income - committed - savings_target, floored at 0.",
            "over_budget=true when the raw value is negative.",
        ],
    }


def savings_timeline(payload: Mapping[str, Any]) -> dict:
    """Months to reach a goal at a fixed monthly contribution (rounded up)."""
    if not isinstance(payload, Mapping):
        raise ValidationError("Request must be an object.")
    rounding = RoundingConfig.from_mapping(payload.get("rounding"))
    goal = parse_amount(payload.get("goal"), name="goal")
    current = parse_amount(payload.get("current", "0"), name="current")
    monthly = parse_amount(payload.get("monthly_contribution"), name="monthly_contribution")
    currency = check_currency([], payload.get("currency"))
    if current >= goal:
        months: int | None = 0
    elif monthly <= 0:
        months = None
    else:
        remaining = goal - current
        months = int((remaining / monthly).to_integral_value(rounding="ROUND_CEILING"))
    return {
        "goal": to_str(quantize(goal, rounding)),
        "current": to_str(quantize(current, rounding)),
        "monthly_contribution": to_str(quantize(monthly, rounding)),
        "months": months,
        "currency": currency,
        "assumptions": [
            "No interest growth assumed (contributions only).",
            "Months rounded up; null when contribution is 0 and goal unmet.",
        ],
    }
