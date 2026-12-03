"""Budget-side calculations: normalization, cash flow, ratios, allocation.

Formulas (documented in docs/financial-methodology.md):
  monthly(amount, frequency) = amount * periods_per_year / 12
  cash_flow = total_income - total_expenses
  savings_rate = savings / total_income
  DTI = monthly_debt_payments / gross_monthly_income
  emergency_coverage = emergency_savings / monthly_essential_expenses
  safe_to_spend = income - committed - savings_target - upcoming_bills
  savings_timeline = ceil((goal - current) / monthly_contribution)
  envelope remaining = planned - spent; rollover per rule (carry/reset/cap)
  true_cost = price + tax + fees; affordable when safe_to_spend >= true_cost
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
    "ROLLOVER_RULES",
    "SPLIT_METHODS",
    "EMERGENCY_TIERS",
    "normalize_entries",
    "cash_flow",
    "savings_rate",
    "debt_to_income",
    "emergency_coverage",
    "budget_allocation",
    "safe_to_spend",
    "savings_timeline",
    "budget_envelopes",
    "affordability_true_cost",
    "health_bundle",
    "household_split",
    "goals_allocate",
    "emergency_tiers",
]

PERIODS_PER_YEAR = {
    "weekly": Decimal(52),
    "biweekly": Decimal(26),
    "semi-monthly": Decimal(24),
    "monthly": Decimal(12),
    "quarterly": Decimal(4),
    "annual": Decimal(1),
}

ROLLOVER_RULES = ("carry", "reset", "cap")

SPLIT_METHODS = ("equal", "proportional", "shares", "custom")

EMERGENCY_TIERS = (("starter", 1), ("covered", 3), ("resilient", 6))


def _require_entries(entries: Any, name: str) -> Sequence[Mapping[str, Any]]:
    if not isinstance(entries, Sequence) or isinstance(entries, (str, bytes)):
        raise ValidationError(f"{name} must be a list of entries.")
    for i, entry in enumerate(entries):
        if not isinstance(entry, Mapping):
            raise ValidationError(f"{name}[{i}] must be an object.")
        if "amount" not in entry:
            raise ValidationError(f"{name}[{i}] is missing required field 'amount'.")
    return entries


def _require_objects(entries: Any, name: str) -> Sequence[Mapping[str, Any]]:
    """Like _require_entries but without an 'amount' key (planned/target)."""
    if not isinstance(entries, Sequence) or isinstance(entries, (str, bytes)):
        raise ValidationError(f"{name} must be a list of entries.")
    for i, entry in enumerate(entries):
        if not isinstance(entry, Mapping):
            raise ValidationError(f"{name}[{i}] must be an object.")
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
    """safe_to_spend = income - committed - savings_target - upcoming_bills.

    ``upcoming_bills`` is optional and back-compatible: when absent the
    result matches the original three-term formula. Bills are one-time
    amounts reserved in full (never frequency-normalized).
    """
    if not isinstance(payload, Mapping):
        raise ValidationError("Request must be an object.")
    rounding = RoundingConfig.from_mapping(payload.get("rounding"))
    income_total = _normalized_total(payload.get("income", []), "income", rounding)
    committed = _normalized_total(
        payload.get("committed_expenses", []), "committed_expenses", rounding
    )
    target = parse_amount(payload.get("savings_target", "0"), name="savings_target")
    bills = _require_entries(payload.get("upcoming_bills", []), "upcoming_bills")
    bills_total = Decimal(0)
    bill_lines = []
    for i, bill in enumerate(bills):
        label = bill.get("label", "bill_%d" % i)
        if not isinstance(label, str):
            raise ValidationError(f"upcoming_bills[{i}].label must be a string.")
        amount = parse_amount(bill.get("amount"), name=f"upcoming_bills[{i}].amount")
        bills_total += amount
        bill_lines.append({"label": label, "amount": to_str(quantize(amount, rounding))})
    currency = check_currency(
        list(payload.get("income", [])) + list(payload.get("committed_expenses", []))
        + list(bills),
        payload.get("currency"),
    )
    raw = income_total - committed - target - bills_total
    flagged = raw < 0
    assumptions = [
        "safe_to_spend = income - committed - savings_target - upcoming_bills, "
        "floored at 0.",
        "over_budget=true when the raw value is negative.",
    ]
    if bill_lines:
        assumptions.append(
            "Upcoming bills (%d) are scheduled amounts reserved in full; they "
            "are not frequency-normalized." % len(bill_lines)
        )
    return {
        "income_total": to_str(quantize(income_total, rounding)),
        "committed_total": to_str(quantize(committed, rounding)),
        "savings_target": to_str(quantize(target, rounding)),
        "upcoming_bills_total": to_str(quantize(bills_total, rounding)),
        "bills": bill_lines,
        "safe_to_spend": to_str(quantize(max(raw, Decimal(0)), rounding)),
        "over_budget": flagged,
        "currency": currency,
        "assumptions": assumptions,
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


def budget_envelopes(payload: Mapping[str, Any]) -> dict:
    """Named spending envelopes with per-envelope rollover rules.

    Payload: {envelopes: [{label, planned, spent="0", rollover?, cap?}],
    rollover_default="reset", currency?, rounding?}.
    Rules: carry (unused rolls forward), reset (unused expires),
    cap (rolls forward up to cap). Overspent envelopes never carry debt.
    """
    if not isinstance(payload, Mapping):
        raise ValidationError("Request must be an object.")
    rounding = RoundingConfig.from_mapping(payload.get("rounding"))
    default_rule = payload.get("rollover_default", "reset")
    if default_rule not in ROLLOVER_RULES:
        raise ValidationError(
            f"rollover_default {default_rule!r} unknown; expected one of "
            f"{list(ROLLOVER_RULES)}."
        )
    envelopes = _require_objects(payload.get("envelopes"), "envelopes")
    if not envelopes:
        raise ValidationError("envelopes must contain at least one envelope.")
    currency = check_currency(list(envelopes), payload.get("currency"))
    seen = set()
    lines = []
    planned_total = Decimal(0)
    spent_total = Decimal(0)
    overspent = []
    for i, envelope in enumerate(envelopes):
        label = envelope.get("label", "")
        if not isinstance(label, str) or not label.strip():
            raise ValidationError(f"envelopes[{i}].label must be a non-empty string.")
        label = label.strip()
        if label in seen:
            raise ValidationError(f"Duplicate envelope label {label!r}.")
        seen.add(label)
        rule = envelope.get("rollover", default_rule)
        if rule not in ROLLOVER_RULES:
            raise ValidationError(
                f"envelopes[{i}].rollover {rule!r} unknown; expected one of "
                f"{list(ROLLOVER_RULES)}."
            )
        planned = parse_amount(envelope.get("planned"), name=f"envelopes[{i}].planned")
        spent = parse_amount(
            envelope.get("spent", "0"), name=f"envelopes[{i}].spent"
        )
        cap = None
        if rule == "cap":
            if envelope.get("cap") is None:
                raise ValidationError(
                    f"envelopes[{i}] uses rollover 'cap' but has no cap amount."
                )
            cap = parse_amount(envelope.get("cap"), name=f"envelopes[{i}].cap")
        elif envelope.get("cap") is not None:
            raise ValidationError(
                f"envelopes[{i}] sets cap without rollover 'cap'."
            )
        remaining = planned - spent
        if spent > planned:
            status = "overspent"
            overspent.append(label)
            rollover = Decimal(0)
        elif spent == planned:
            status = "exact"
            rollover = Decimal(0)
        else:
            status = "on_track"
            if rule == "carry":
                rollover = remaining
            elif rule == "cap":
                rollover = min(remaining, cap)
            else:
                rollover = Decimal(0)
        planned_total += planned
        spent_total += spent
        lines.append({
            "label": label,
            "planned": to_str(quantize(planned, rounding)),
            "spent": to_str(quantize(spent, rounding)),
            "remaining": to_str(quantize(remaining, rounding)),
            "status": status,
            "rollover_rule": rule,
            "rollover_amount": to_str(quantize(rollover, rounding)),
            "next_planned": to_str(quantize(planned + rollover, rounding)),
        })
    return {
        "envelopes": lines,
        "planned_total": to_str(quantize(planned_total, rounding)),
        "spent_total": to_str(quantize(spent_total, rounding)),
        "remaining_total": to_str(quantize(planned_total - spent_total, rounding)),
        "overspent": overspent,
        "status": "overspent" if overspent else "balanced",
        "currency": currency,
        "assumptions": [
            "remaining = planned - spent per envelope (negative when overspent).",
            "carry rolls unused funds forward; reset expires them; cap rolls "
            "forward up to the cap.",
            "Overspent envelopes carry nothing forward; reallocate explicitly.",
        ],
    }


def affordability_true_cost(payload: Mapping[str, Any]) -> dict:
    """True cost of a purchase (price + tax + fees) vs safe-to-spend.

    Payload: {price, tax_rate? xor tax_amount?, fees? [{label?, amount}],
    safe_to_spend? xor income-block {income, committed_expenses?,
    savings_target?, upcoming_bills?}, currency?, rounding?}.
    """
    if not isinstance(payload, Mapping):
        raise ValidationError("Request must be an object.")
    rounding = RoundingConfig.from_mapping(payload.get("rounding"))
    price = parse_amount(payload.get("price"), name="price")
    has_rate = payload.get("tax_rate") is not None
    has_amount = payload.get("tax_amount") is not None
    if has_rate and has_amount:
        raise ValidationError("Pass tax_rate or tax_amount, not both.")
    if has_rate:
        rate = parse_amount(payload.get("tax_rate"), name="tax_rate")
        if rate >= 1:
            raise ValidationError(
                "tax_rate looks like a percent, not a fraction; pass "
                '"0.0825" for 8.25%.'
            )
        tax = price * rate
    elif has_amount:
        tax = parse_amount(payload.get("tax_amount"), name="tax_amount")
    else:
        tax = Decimal(0)
    fees = _require_entries(payload.get("fees", []), "fees")
    fee_lines = []
    fees_total = Decimal(0)
    for i, fee in enumerate(fees):
        label = fee.get("label", "fee_%d" % i)
        if not isinstance(label, str):
            raise ValidationError(f"fees[{i}].label must be a string.")
        amount = parse_amount(fee.get("amount"), name=f"fees[{i}].amount")
        fees_total += amount
        fee_lines.append(
            {"label": label, "amount": to_str(quantize(amount, rounding))}
        )
    if payload.get("safe_to_spend") is not None and payload.get("income") is not None:
        raise ValidationError(
            "Pass safe_to_spend or an income block to derive it, not both."
        )
    if payload.get("safe_to_spend") is not None:
        safe = parse_amount(payload.get("safe_to_spend"), name="safe_to_spend")
        safe_source = "direct"
        over_budget = None
        currency = check_currency(list(fees), payload.get("currency"))
    elif payload.get("income") is not None:
        derived = safe_to_spend({
            "income": payload.get("income", []),
            "committed_expenses": payload.get("committed_expenses", []),
            "savings_target": payload.get("savings_target", "0"),
            "upcoming_bills": payload.get("upcoming_bills", []),
            "currency": payload.get("currency"),
            "rounding": payload.get("rounding"),
        })
        # check_currency inside safe_to_spend already guarded income-block
        # codes; fees join the guard here.
        currency = check_currency(
            list(fees) + [{"currency": derived["currency"]}],
            payload.get("currency"),
        )
        safe = Decimal(derived["safe_to_spend"])
        safe_source = "derived"
        over_budget = derived["over_budget"]
    else:
        raise ValidationError(
            "Pass safe_to_spend or income (with optional committed_expenses, "
            "savings_target, upcoming_bills) to compare against."
        )
    true_cost = price + tax + fees_total
    affordable = safe >= true_cost
    shortfall = max(true_cost - safe, Decimal(0))
    return {
        "price": to_str(quantize(price, rounding)),
        "tax": to_str(quantize(tax, rounding)),
        "fees_total": to_str(quantize(fees_total, rounding)),
        "fees": fee_lines,
        "true_cost": to_str(quantize(true_cost, rounding)),
        "safe_to_spend": to_str(quantize(safe, rounding)),
        "safe_source": safe_source,
        "over_budget": over_budget,
        "affordable": affordable,
        "shortfall": to_str(quantize(shortfall, rounding)),
        "verdict": "affordable" if affordable else "not_affordable",
        "currency": currency,
        "assumptions": [
            "true_cost = price + tax + fees (one-time amounts, not normalized).",
            "Affordable when safe-to-spend covers the full true cost.",
            "Derived safe-to-spend uses the same bill-aware formula as "
            "safe_to_spend; direct figures are taken as given.",
        ],
    }


def health_bundle(payload: Mapping[str, Any]) -> dict:
    """Ratio bundle (savings rate, DTI, coverage) + plain-language bands.

    Payload: {income, savings, debt_payments, emergency_savings,
    essential_expenses, currency?, rounding?}. Composes savings_rate,
    debt_to_income, and emergency_coverage on one consistent currency.
    """
    if not isinstance(payload, Mapping):
        raise ValidationError("Request must be an object.")
    rounding = RoundingConfig.from_mapping(payload.get("rounding"))
    income = payload.get("income", [])
    debt_payments = payload.get("debt_payments", [])
    essential_expenses = payload.get("essential_expenses", [])
    currency = check_currency(
        list(_require_entries(income, "income"))
        + list(_require_entries(debt_payments, "debt_payments"))
        + list(_require_entries(essential_expenses, "essential_expenses")),
        payload.get("currency"),
    )
    base = {"currency": currency, "rounding": payload.get("rounding")}
    rate_out = savings_rate({**base, "income": income,
                             "savings": payload.get("savings", "0")})
    dti_out = debt_to_income({**base, "income": income,
                              "debt_payments": debt_payments})
    cover_out = emergency_coverage({
        **base, "emergency_savings": payload.get("emergency_savings", "0"),
        "essential_expenses": essential_expenses,
    })
    rate = Decimal(rate_out["savings_rate"]) if rate_out["savings_rate"] else None
    dti = Decimal(dti_out["dti"]) if dti_out["dti"] else None
    cover = Decimal(cover_out["coverage_months"]) if cover_out["coverage_months"] else None
    # Higher-is-better bands evaluated top-down; DTI is lower-is-better.
    if rate is None:
        rate_band = "unknown"
    elif rate >= Decimal("0.20"):
        rate_band = "strong"
    elif rate >= Decimal("0.10"):
        rate_band = "building"
    elif rate >= Decimal("0.03"):
        rate_band = "starting"
    else:
        rate_band = "foundations"
    if dti is None:
        dti_band = "unknown"
    elif dti <= Decimal("0.20"):
        dti_band = "low"
    elif dti <= Decimal("0.36"):
        dti_band = "manageable"
    else:
        dti_band = "high"
    if cover is None:
        cover_band = "unknown"
    elif cover >= Decimal(6):
        cover_band = "resilient"
    elif cover >= Decimal(3):
        cover_band = "covered"
    elif cover >= Decimal(1):
        cover_band = "starter"
    else:
        cover_band = "building"
    return {
        "income_total": rate_out["income_total"],
        "savings": rate_out["savings"],
        "savings_rate": rate_out["savings_rate"],
        "savings_band": rate_band,
        "debt_payments_total": dti_out["debt_payments_total"],
        "dti": dti_out["dti"],
        "dti_band": dti_band,
        "emergency_savings": cover_out["emergency_savings"],
        "monthly_essentials": cover_out["monthly_essentials"],
        "coverage_months": cover_out["coverage_months"],
        "coverage_band": cover_band,
        "band_guide": {
            "savings_rate": "strong (20%+) / building (10-20%) / starting "
                            "(3-10%) / foundations (under 3%).",
            "dti": "low (20% or less) / manageable (20-36%) / high (over 36%).",
            "coverage": "resilient (6+ mo) / covered (3-6 mo) / starter "
                        "(1-3 mo) / building (under 1 mo).",
        },
        "currency": currency,
        "assumptions": [
            "One consistent currency across income, debt payments, and "
            "essentials; mixed codes are refused.",
            "Bands are rough guidance from common rules of thumb, not advice.",
            "Null ratios (zero income or zero essentials) report band "
            "'unknown' instead of a number.",
        ],
    }


def _split_shares(total: Decimal, weights: Sequence[Decimal],
                  rounding: RoundingConfig) -> list:
    """Split total by weights; the last share absorbs rounding dust."""
    weight_total = sum(weights, Decimal(0))
    if weight_total <= 0:
        raise ValidationError("Split weights must sum to more than zero.")
    shares = []
    assigned = Decimal(0)
    for weight in weights[:-1]:
        share = quantize(total * weight / weight_total, rounding)
        shares.append(share)
        assigned += share
    shares.append(quantize(total - assigned, rounding))
    return shares


def household_split(payload: Mapping[str, Any]) -> dict:
    """Fair multi-member splits for shared expenses.

    Payload: {members: [{name, income?}], expenses: [{label, amount,
    method?, shares?, amounts?}], method="equal", currency?, rounding?}.
    Methods: equal, proportional (by income), shares (weight list),
    custom (exact per-member amounts).
    """
    if not isinstance(payload, Mapping):
        raise ValidationError("Request must be an object.")
    rounding = RoundingConfig.from_mapping(payload.get("rounding"))
    default_method = payload.get("method", "equal")
    if default_method not in SPLIT_METHODS:
        raise ValidationError(
            f"method {default_method!r} unknown; expected one of "
            f"{list(SPLIT_METHODS)}."
        )
    members = payload.get("members")
    if not isinstance(members, Sequence) or isinstance(members, (str, bytes)):
        raise ValidationError("members must be a list of member objects.")
    if not members:
        raise ValidationError("members must contain at least one member.")
    names = []
    incomes: list = []
    for i, member in enumerate(members):
        if not isinstance(member, Mapping):
            raise ValidationError(f"members[{i}] must be an object.")
        name = member.get("name", "")
        if not isinstance(name, str) or not name.strip():
            raise ValidationError(f"members[{i}].name must be a non-empty string.")
        if name.strip() in names:
            raise ValidationError(f"Duplicate member name {name.strip()!r}.")
        names.append(name.strip())
        if member.get("income") is None:
            incomes.append(None)
        else:
            incomes.append(parse_amount(member.get("income"),
                                        name=f"members[{i}].income"))
    expenses = _require_entries(payload.get("expenses"), "expenses")
    if not expenses:
        raise ValidationError("expenses must contain at least one expense.")
    currency = check_currency(list(expenses), payload.get("currency"))
    totals = [Decimal(0)] * len(names)
    breakdown = []
    for i, expense in enumerate(expenses):
        label = expense.get("label", "")
        if not isinstance(label, str) or not label.strip():
            raise ValidationError(f"expenses[{i}].label must be a non-empty string.")
        total = parse_amount(expense.get("amount"), name=f"expenses[{i}].amount")
        method = expense.get("method", default_method)
        if method not in SPLIT_METHODS:
            raise ValidationError(
                f"expenses[{i}].method {method!r} unknown; expected one of "
                f"{list(SPLIT_METHODS)}."
            )
        if method == "equal":
            shares = _split_shares(total, [Decimal(1)] * len(names), rounding)
        elif method == "proportional":
            if any(income is None for income in incomes):
                raise ValidationError(
                    f"expenses[{i}] uses proportional split but a member "
                    "has no income."
                )
            if sum(incomes, Decimal(0)) <= 0:
                raise ValidationError(
                    f"expenses[{i}] cannot split proportionally on zero "
                    "total income."
                )
            shares = _split_shares(total, list(incomes), rounding)
        elif method == "shares":
            raw = expense.get("shares")
            if not isinstance(raw, Sequence) or isinstance(raw, (str, bytes)):
                raise ValidationError(f"expenses[{i}].shares must be a list.")
            if len(raw) != len(names):
                raise ValidationError(
                    f"expenses[{i}].shares has {len(raw)} entries for "
                    f"{len(names)} members."
                )
            weights = [parse_amount(value, name=f"expenses[{i}].shares[{j}]")
                       for j, value in enumerate(raw)]
            shares = _split_shares(total, weights, rounding)
        else:  # custom
            raw = expense.get("amounts")
            if not isinstance(raw, Sequence) or isinstance(raw, (str, bytes)):
                raise ValidationError(f"expenses[{i}].amounts must be a list.")
            if len(raw) != len(names):
                raise ValidationError(
                    f"expenses[{i}].amounts has {len(raw)} entries for "
                    f"{len(names)} members."
                )
            shares = [quantize(parse_amount(value, name=f"expenses[{i}].amounts[{j}]"),
                               rounding)
                      for j, value in enumerate(raw)]
            if sum(shares, Decimal(0)) != quantize(total, rounding):
                raise ValidationError(
                    f"expenses[{i}].amounts sum to "
                    f"{to_str(sum(shares, Decimal(0)))} but the expense is "
                    f"{to_str(quantize(total, rounding))}."
                )
        for j, share in enumerate(shares):
            totals[j] += share
        breakdown.append({
            "label": label.strip(),
            "total": to_str(quantize(total, rounding)),
            "method": method,
            "shares": [{"name": names[j], "owes": to_str(shares[j])}
                       for j in range(len(names))],
        })
    return {
        "members": list(names),
        "breakdown": breakdown,
        "totals": [{"name": names[j], "owes": to_str(quantize(totals[j], rounding))}
                   for j in range(len(names))],
        "currency": currency,
        "assumptions": [
            "Rounded shares go to every member except the last, who absorbs "
            "the rounding remainder so shares always sum to the total.",
            "Proportional splits use monthly-equivalent incomes as given; "
            "annual figures must be converted first.",
            "Custom amounts must sum exactly to the expense amount.",
        ],
    }


def _check_priority(value: Any, name: str) -> int | None:
    if value is None:
        return None
    if isinstance(value, bool) or not isinstance(value, int) or value < 0:
        raise ValidationError(f"{name} must be an integer >= 0.")
    return value


def goals_allocate(payload: Mapping[str, Any]) -> dict:
    """Allocate one pool across prioritized savings goals.

    Payload: {available, goals: [{label, target, current="0", priority?,
    minimum="0"}], currency?, rounding?}. Minimums fund first in priority
    order, then remaining need in the same order. Lower priority first;
    goals without priority fund last in listed order.
    """
    if not isinstance(payload, Mapping):
        raise ValidationError("Request must be an object.")
    rounding = RoundingConfig.from_mapping(payload.get("rounding"))
    available = parse_amount(payload.get("available"), name="available")
    goals = _require_objects(payload.get("goals"), "goals")
    if not goals:
        raise ValidationError("goals must contain at least one goal.")
    currency = check_currency(list(goals), payload.get("currency"))
    parsed = []
    seen = set()
    for i, goal in enumerate(goals):
        label = goal.get("label", "")
        if not isinstance(label, str) or not label.strip():
            raise ValidationError(f"goals[{i}].label must be a non-empty string.")
        label = label.strip()
        if label in seen:
            raise ValidationError(f"Duplicate goal label {label!r}.")
        seen.add(label)
        target = parse_amount(goal.get("target"), name=f"goals[{i}].target")
        current = parse_amount(goal.get("current", "0"), name=f"goals[{i}].current")
        minimum = parse_amount(goal.get("minimum", "0"), name=f"goals[{i}].minimum")
        priority = _check_priority(goal.get("priority"), f"goals[{i}].priority")
        need = max(target - current, Decimal(0))
        parsed.append({
            "label": label, "target": target, "current": current,
            "minimum": minimum, "priority": priority, "need": need,
            "index": i, "overfunded": current > target,
        })
    order = sorted(parsed, key=lambda g: (g["priority"] is None,
                                          g["priority"] or 0, g["index"]))
    remaining = available
    for goal in order:
        give = min(goal["minimum"], goal["need"], remaining)
        goal["allocated"] = quantize(give, rounding)
        remaining -= give
    for goal in order:
        give = min(goal["need"] - goal["allocated"], remaining)
        goal["allocated"] = quantize(goal["allocated"] + give, rounding)
        remaining -= give
    # Fix any rounding dust so allocated never exceeds need.
    for goal in order:
        if goal["allocated"] > goal["need"]:
            remaining += goal["allocated"] - goal["need"]
            goal["allocated"] = quantize(goal["need"], rounding)
    total_need = sum((g["need"] for g in parsed), Decimal(0))
    total_allocated = sum((g["allocated"] for g in parsed), Decimal(0))
    minimums_required = sum((min(g["minimum"], g["need"]) for g in parsed),
                            Decimal(0))
    if available < minimums_required:
        status = "underfunded"
    elif total_allocated >= total_need:
        status = "funded"
    else:
        status = "partial"
    allocations = [{
        "label": g["label"],
        "priority": g["priority"],
        "target": to_str(quantize(g["target"], rounding)),
        "current": to_str(quantize(g["current"], rounding)),
        "need": to_str(quantize(g["need"], rounding)),
        "minimum": to_str(quantize(g["minimum"], rounding)),
        "allocated": to_str(g["allocated"]),
        "funded_after": to_str(quantize(g["current"] + g["allocated"], rounding)),
        "fully_funded": g["allocated"] >= g["need"],
        "overfunded": g["overfunded"],
    } for g in order]
    return {
        "available": to_str(quantize(available, rounding)),
        "allocations": allocations,
        "total_need": to_str(quantize(total_need, rounding)),
        "total_allocated": to_str(quantize(total_allocated, rounding)),
        "unallocated": to_str(quantize(max(remaining, Decimal(0)), rounding)),
        "status": status,
        "currency": currency,
        "assumptions": [
            "Goals fund in priority order (lower first; unprioritized last "
            "in listed order): minimums first, then remaining need.",
            "Allocations never exceed remaining need; extra stays unallocated.",
            "underfunded means even the minimums do not fit the pool.",
        ],
    }


def emergency_tiers(payload: Mapping[str, Any]) -> dict:
    """Tiered emergency-fund targets (1/3/6 months) + fill timelines.

    Payload: {essential_expenses, current_savings="0",
    monthly_contribution="0", currency?, rounding?}.
    """
    if not isinstance(payload, Mapping):
        raise ValidationError("Request must be an object.")
    rounding = RoundingConfig.from_mapping(payload.get("rounding"))
    monthly = _normalized_total(
        payload.get("essential_expenses", []), "essential_expenses", rounding
    )
    current = parse_amount(payload.get("current_savings", "0"),
                           name="current_savings")
    monthly_pay = parse_amount(payload.get("monthly_contribution", "0"),
                               name="monthly_contribution")
    currency = check_currency(payload.get("essential_expenses", []),
                              payload.get("currency"))
    if monthly == 0:
        tiers = [{"tier": name, "months": months, "target": to_str(quantize(Decimal(0))),
                  "remaining": to_str(quantize(Decimal(0))), "months_to_fill": 0}
                 for name, months in EMERGENCY_TIERS]
        return {
            "monthly_essentials": to_str(quantize(monthly, rounding)),
            "current_savings": to_str(quantize(current, rounding)),
            "monthly_contribution": to_str(quantize(monthly_pay, rounding)),
            "tiers": tiers,
            "current_tier": "none",
            "next_tier": None,
            "status": "no_target",
            "currency": currency,
            "assumptions": [
                "No essential expenses stated, so every tier target is 0.",
                "State monthly essentials to size the 1/3/6-month tiers.",
            ],
        }
    tiers = []
    for name, months in EMERGENCY_TIERS:
        target = monthly * months
        remaining = max(target - current, Decimal(0))
        if remaining == 0:
            fill = 0
        elif monthly_pay <= 0:
            fill = None
        else:
            fill = int((remaining / monthly_pay).to_integral_value(
                rounding="ROUND_CEILING"))
        tiers.append({
            "tier": name,
            "months": months,
            "target": to_str(quantize(target, rounding)),
            "remaining": to_str(quantize(remaining, rounding)),
            "months_to_fill": fill,
        })
    current_tier = "none"
    next_tier = None
    for tier in tiers:
        if Decimal(tier["remaining"]) == 0:
            current_tier = tier["tier"]
        elif next_tier is None:
            next_tier = tier["tier"]
    if current_tier == "resilient":
        status = "resilient"
    elif monthly_pay <= 0:
        status = "stalled"
    else:
        status = "on_track"
    return {
        "monthly_essentials": to_str(quantize(monthly, rounding)),
        "current_savings": to_str(quantize(current, rounding)),
        "monthly_contribution": to_str(quantize(monthly_pay, rounding)),
        "tiers": tiers,
        "current_tier": current_tier,
        "next_tier": next_tier,
        "status": status,
        "currency": currency,
        "assumptions": [
            "Tiers are 1 month (starter), 3 months (covered), 6 months "
            "(resilient) of essential spending.",
            "No interest growth assumed; months rounded up, null when the "
            "contribution is 0 and the tier is unmet.",
        ],
    }
