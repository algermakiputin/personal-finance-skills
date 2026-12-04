"""Debt-side calculations: accrual, snowball/avalanche, schedules, comparison.

Conventions (docs/financial-methodology.md):
  monthly_interest = balance * APR / 12, accrued then payment applied.
  Snowball: fixed order by starting balance ascending.
  Avalanche: fixed order by APR descending (ties: balance ascending).
  Total monthly budget = sum(original minimums) + extra, held constant.
  Final month pays only what is owed. Cap: 1200 months.
"""

from __future__ import annotations

from copy import deepcopy
from decimal import Decimal
from typing import Any, Mapping, Sequence

from .budget import normalize_entries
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
    "MAX_MONTHS",
    "monthly_interest",
    "simulate",
    "compare_strategies",
    "reset_plan",
]

MAX_MONTHS = 1200


def _parse_apr(value: Any, name: str) -> Decimal:
    """APR as a decimal fraction: "0.1999" or 19.99 with percent flag."""
    if isinstance(value, Mapping):
        number = value.get("value")
        percent = value.get("percent", False)
        if percent:
            return parse_amount(number, name=name) / Decimal(100)
        return parse_amount(number, name=name)
    return parse_amount(value, name=name)


def _require_debts(debts: Any) -> list:
    if not isinstance(debts, Sequence) or isinstance(debts, (str, bytes)):
        raise ValidationError("debts must be a list of debt objects.")
    if not debts:
        raise ValidationError("debts must contain at least one debt.")
    parsed = []
    for i, debt in enumerate(debts):
        if not isinstance(debt, Mapping):
            raise ValidationError(f"debts[{i}] must be an object.")
        for key in ("label", "balance", "apr", "minimum_payment"):
            if key not in debt:
                raise ValidationError(f"debts[{i}] is missing required field {key!r}.")
        label = debt["label"]
        if not isinstance(label, str) or not label.strip():
            raise ValidationError(f"debts[{i}].label must be a non-empty string.")
        balance = parse_amount(debt["balance"], name=f"debts[{i}].balance")
        if balance == 0:
            raise ValidationError(f"debts[{i}].balance must be > 0.")
        apr = _parse_apr(debt["apr"], f"debts[{i}].apr")
        if apr >= 1:
            # Likely a percent given as a fraction (e.g. 19.99 instead of
            # 0.1999): refuse rather than silently mischarge 1900% APR.
            raise ValidationError(
                f"debts[{i}].apr={apr} looks like a percent, not a fraction; "
                "pass \"0.1999\" or {\"value\": \"19.99\", \"percent\": true}."
            )
        minimum = parse_amount(debt["minimum_payment"], name=f"debts[{i}].minimum_payment")
        if minimum == 0:
            raise ValidationError(f"debts[{i}].minimum_payment must be > 0.")
        promo_apr: Decimal | None = None
        promo_months = 0
        if "promo_apr" in debt or "promo_months" in debt:
            if "promo_apr" not in debt or "promo_months" not in debt:
                raise ValidationError(
                    f"debts[{i}] must set both promo_apr and promo_months."
                )
            promo_apr = _parse_apr(debt["promo_apr"], f"debts[{i}].promo_apr")
            if promo_apr >= 1:
                raise ValidationError(f"debts[{i}].promo_apr looks like a percent.")
            months = debt["promo_months"]
            if isinstance(months, bool) or not isinstance(months, int) or months < 0:
                raise ValidationError(f"debts[{i}].promo_months must be an int >= 0.")
            promo_months = months
        parsed.append(
            {
                "label": label.strip(),
                "balance": balance,
                "apr": apr,
                "minimum_payment": minimum,
                "promo_apr": promo_apr,
                "promo_months": promo_months,
            }
        )
    labels = [d["label"] for d in parsed]
    if len(set(labels)) != len(labels):
        raise ValidationError("Debt labels must be unique.")
    return parsed


def monthly_interest(balance: Decimal, apr: Decimal, rounding: RoundingConfig) -> Decimal:
    """One month of interest: balance * APR / 12, rounded to cents."""
    return quantize(balance * apr / Decimal(12), rounding)


def _effective_apr(debt: Mapping[str, Any], month_index: int) -> Decimal:
    if debt["promo_apr"] is not None and month_index < debt["promo_months"]:
        return debt["promo_apr"]
    return debt["apr"]


def _order(debts: list, strategy: str) -> list:
    if strategy == "snowball":
        return sorted(range(len(debts)), key=lambda i: debts[i]["balance"])
    if strategy == "avalanche":
        return sorted(range(len(debts)), key=lambda i: (-debts[i]["apr"], debts[i]["balance"]))
    raise ValidationError(f"Unknown strategy {strategy!r}; expected snowball | avalanche.")


def simulate(payload: Mapping[str, Any]) -> dict:
    """Simulate one payoff strategy; returns schedule + totals.

    Payload: {debts, strategy, extra_payment="0", currency?, rounding?}.
    """
    if not isinstance(payload, Mapping):
        raise ValidationError("Request must be an object.")
    rounding = RoundingConfig.from_mapping(payload.get("rounding"))
    debts = _require_debts(payload.get("debts"))
    strategy = payload.get("strategy", "avalanche")
    extra = parse_amount(payload.get("extra_payment", "0"), name="extra_payment")
    currency = check_currency(payload.get("debts", []), payload.get("currency"))
    order = _order(debts, strategy)

    assumptions = Assumptions()
    assumptions.add("Monthly interest = balance x APR / 12, accrued then paid.")
    assumptions.add(
        "Snowball orders by starting balance ascending; avalanche by APR "
        "descending (balance breaks ties); order is fixed for the run."
    )
    assumptions.add(
        "Total monthly budget = sum of original minimums + extra, held "
        "constant until the last debt clears; final month pays only the "
        "amount owed."
    )
    assumptions.add(
        "Real issuers often compound daily on average daily balance, so "
        "this monthly convention slightly understates true cost."
    )
    if any(d["promo_apr"] is not None for d in debts):
        assumptions.add(
            "Promo APR applies for the first promo_months simulated months, "
            "then the standard APR; avalanche ordering uses standard APR."
        )

    balances = [d["balance"] for d in debts]
    minimums = [d["minimum_payment"] for d in debts]
    monthly_budget = sum(minimums, Decimal(0)) + extra

    # Pre-check: every debt's minimum must cover its first-month interest,
    # else it can never amortize even before the waterfall helps it.
    for i, debt in enumerate(debts):
        first_interest = monthly_interest(balances[i], _effective_apr(debt, 0), rounding)
        if minimums[i] <= first_interest and not (
            strategy == "snowball" and i == order[0] or strategy == "avalanche" and i == order[0]
        ):
            pass  # non-priority debts may still clear once waterfall arrives
        if minimums[i] <= first_interest and len(debts) == 1:
            return _failure(
                strategy, currency, rounding, assumptions,
                f"minimum payment {minimums[i]} does not cover first-month "
                f"interest {first_interest} for {debt['label']!r}: debt never amortizes.",
            )

    schedule: list = []
    total_interest = Decimal(0)
    total_paid = Decimal(0)
    payoff_month: dict = {}
    month = 0
    remaining = set(range(len(debts)))

    while remaining:
        if month >= MAX_MONTHS:
            return _failure(
                strategy, currency, rounding, assumptions,
                f"Schedule exceeded {MAX_MONTHS} months; check minimums vs interest.",
            )
        # 1. Accrue interest on all open debts.
        interests = {}
        for i in list(remaining):
            apr = _effective_apr(debts[i], month)
            interest = monthly_interest(balances[i], apr, rounding)
            balances[i] = quantize(balances[i] + interest, rounding)
            interests[i] = interest
            total_interest += interest
        # 2. Waterfall: minimums first, then leftover to priority order.
        month_budget = monthly_budget
        payments: dict = {i: Decimal(0) for i in remaining}
        for i in list(remaining):
            pay = min(minimums[i], balances[i])
            payments[i] += pay
            balances[i] = quantize(balances[i] - pay, rounding)
            month_budget -= pay
        for i in order:
            if i not in remaining or month_budget <= 0:
                continue
            # Non-amortizing guard: priority debt still growing means the
            # whole budget cannot cover interest -> fail honestly.
            pay = min(month_budget, balances[i])
            payments[i] += pay
            balances[i] = quantize(balances[i] - pay, rounding)
            month_budget -= pay
        # 3. Detect stagnation: no balance decreased this month.
        for i in list(remaining):
            if payments[i] <= interests[i] and balances[i] > 0:
                # Only fatal if this debt received the full waterfall
                # (i.e. it is the priority target and budget is exhausted).
                is_target = all(j not in remaining or j == i or order.index(j) > order.index(i) for j in remaining)
                if is_target and month_budget <= 0:
                    return _failure(
                        strategy, currency, rounding, assumptions,
                        f"{debts[i]['label']!r} is non-amortizing: payment "
                        f"{payments[i]} <= monthly interest {interests[i]}.",
                    )
        month += 1
        month_paid = sum(payments.values(), Decimal(0))
        total_paid += month_paid
        schedule.append(
            {
                "month": month,
                "payments": {
                    debts[i]["label"]: to_str(quantize(payments[i], rounding))
                    for i in sorted(payments)
                },
                "interest": {
                    debts[i]["label"]: to_str(interests[i]) for i in sorted(interests)
                },
                "remaining": {
                    debts[i]["label"]: to_str(quantize(balances[i], rounding))
                    for i in sorted(remaining)
                },
                "month_total": to_str(quantize(month_paid, rounding)),
            }
        )
        for i in list(remaining):
            if balances[i] <= 0:
                remaining.discard(i)
                payoff_month[debts[i]["label"]] = month

    return {
        "status": "paid_off",
        "strategy": strategy,
        "months": month,
        "total_interest": to_str(quantize(total_interest, rounding)),
        "total_paid": to_str(quantize(total_paid, rounding)),
        "monthly_budget": to_str(quantize(monthly_budget, rounding)),
        "payoff_order": sorted(payoff_month, key=lambda label: payoff_month[label]),
        "payoff_month": payoff_month,
        "schedule": schedule,
        "currency": currency,
        "assumptions": assumptions.as_list(),
    }


def _failure(strategy, currency, rounding, assumptions, reason: str) -> dict:
    return {
        "status": "non_amortizing",
        "strategy": strategy,
        "months": None,
        "total_interest": None,
        "total_paid": None,
        "monthly_budget": None,
        "payoff_order": [],
        "payoff_month": {},
        "schedule": [],
        "currency": currency,
        "assumptions": assumptions.as_list(),
        "failure_reason": reason,
    }


def compare_strategies(payload: Mapping[str, Any]) -> dict:
    """Run snowball + avalanche on the same inputs and compare totals."""
    if not isinstance(payload, Mapping):
        raise ValidationError("Request must be an object.")
    base = deepcopy(dict(payload))
    results = {}
    for strategy in ("snowball", "avalanche"):
        base["strategy"] = strategy
        sim = simulate(base)
        results[strategy] = {
            "status": sim["status"],
            "months": sim["months"],
            "total_interest": sim["total_interest"],
            "total_paid": sim["total_paid"],
            "payoff_order": sim["payoff_order"],
        }
        if sim["status"] != "paid_off":
            results[strategy]["failure_reason"] = sim["failure_reason"]
    winner = None
    if all(r["status"] == "paid_off" for r in results.values()):
        si, ai = Decimal(results["snowball"]["total_interest"]), Decimal(
            results["avalanche"]["total_interest"]
        )
        if ai < si:
            winner = "avalanche"
        elif si < ai:
            winner = "snowball"
        else:
            winner = "tie"
    return {
        "snowball": results["snowball"],
        "avalanche": results["avalanche"],
        "lower_interest_strategy": winner,
        "currency": check_currency(payload.get("debts", []), payload.get("currency")),
        "assumptions": [
            "Both strategies simulated on identical inputs and budget.",
            "lower_interest_strategy compares total interest only.",
        ],
    }


def reset_plan(payload: Mapping[str, Any]) -> dict:
    """30-day minimums-first stabilization plan.

    Payload: {income, essentials, debts? [{label, minimum_payment}],
    buffer_target="0", savings_target="0", currency?, rounding?}.
    Triage order: essentials, then every debt minimum, then buffer top-up
    to target, then the savings target; whatever remains is extra.
    Status: stable (extra left), tight (exactly covered), shortfall
    (income does not cover essentials + minimums).
    """
    if not isinstance(payload, Mapping):
        raise ValidationError("Request must be an object.")
    rounding = RoundingConfig.from_mapping(payload.get("rounding"))
    income_in = payload.get("income", [])
    essentials_in = payload.get("essentials", [])
    if not isinstance(income_in, Sequence) or isinstance(income_in, (str, bytes)):
        raise ValidationError("income must be a list of entries.")
    if not isinstance(essentials_in, Sequence) or isinstance(
            essentials_in, (str, bytes)):
        raise ValidationError("essentials must be a list of entries.")
    debts_in = payload.get("debts", [])
    if not isinstance(debts_in, Sequence) or isinstance(debts_in, (str, bytes)):
        raise ValidationError("debts must be a list of debt objects.")
    minimums = []
    for i, debt in enumerate(debts_in):
        if not isinstance(debt, Mapping):
            raise ValidationError(f"debts[{i}] must be an object.")
        label = debt.get("label", "")
        if not isinstance(label, str) or not label.strip():
            raise ValidationError(f"debts[{i}].label must be a non-empty string.")
        minimum = parse_amount(debt.get("minimum_payment"),
                               name=f"debts[{i}].minimum_payment")
        entry = {"label": label.strip(), "amount": to_str(minimum)}
        if debt.get("currency") is not None:
            entry["currency"] = debt["currency"]
        minimums.append(entry)
    currency = check_currency(
        list(income_in) + list(essentials_in) + minimums, payload.get("currency")
    )
    income_total = Decimal(normalize_entries(income_in, rounding=rounding)["total"])
    essentials_total = Decimal(
        normalize_entries(essentials_in, rounding=rounding)["total"]
    )
    minimums_total = Decimal(
        normalize_entries(
            [{"label": m["label"], "amount": m["amount"],
              "frequency": "monthly",
              **({"currency": m["currency"]} if "currency" in m else {})}
             for m in minimums],
            rounding=rounding,
        )["total"]
    )
    buffer_target = parse_amount(payload.get("buffer_target", "0"),
                                 name="buffer_target")
    savings_target = parse_amount(payload.get("savings_target", "0"),
                                  name="savings_target")
    committed = essentials_total + minimums_total
    shortfall = max(committed - income_total, Decimal(0))
    if shortfall > 0:
        buffer_funded = Decimal(0)
        savings_funded = Decimal(0)
        extra = Decimal(0)
        status = "shortfall"
    else:
        rest = income_total - committed
        buffer_funded = min(rest, buffer_target)
        rest -= buffer_funded
        savings_funded = min(rest, savings_target)
        rest -= savings_funded
        extra = rest
        status = "stable" if extra > 0 else "tight"
    steps = [
        {"step": 1, "action": "Cover essentials (rent, food, transport, bills).",
         "amount": to_str(quantize(essentials_total, rounding))},
        {"step": 2, "action": "Pay every debt minimum on time; no extra yet.",
         "amount": to_str(quantize(minimums_total, rounding))},
        {"step": 3, "action": "Top up the buffer toward its target.",
         "amount": to_str(quantize(buffer_funded, rounding))},
        {"step": 4, "action": "Move the savings target.",
         "amount": to_str(quantize(savings_funded, rounding))},
        {"step": 5, "action": "Extra available after the minimums-first order.",
         "amount": to_str(quantize(extra, rounding))},
    ]
    if status == "shortfall":
        steps.append({
            "step": 6,
            "action": "Income falls short: pause savings and non-essentials, "
                      "then cover essentials and minimums before anything else.",
            "amount": to_str(quantize(shortfall, rounding)),
        })
    return {
        "income_total": to_str(quantize(income_total, rounding)),
        "essentials_total": to_str(quantize(essentials_total, rounding)),
        "minimums_total": to_str(quantize(minimums_total, rounding)),
        "committed_total": to_str(quantize(committed, rounding)),
        "buffer_target": to_str(quantize(buffer_target, rounding)),
        "buffer_funded": to_str(quantize(buffer_funded, rounding)),
        "savings_target": to_str(quantize(savings_target, rounding)),
        "savings_funded": to_str(quantize(savings_funded, rounding)),
        "extra_available": to_str(quantize(extra, rounding)),
        "shortfall": to_str(quantize(shortfall, rounding)),
        "status": status,
        "steps": steps,
        "currency": currency,
        "assumptions": [
            "Minimums-first order: essentials, debt minimums, buffer, "
            "savings target, then extra.",
            "Income and essentials are monthly-normalized; minimums and "
            "targets are taken as monthly amounts.",
            "A shortfall pauses savings and extras; it never invents income.",
        ],
    }
