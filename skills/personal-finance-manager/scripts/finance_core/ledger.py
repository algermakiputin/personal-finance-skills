"""Portable financial ledger: versioned workspace model + deterministic ops.

A workspace is a plain dict that mirrors the on-disk ``my-finances/`` layout::

    manifest.json  profile.json  accounts.json  transactions.csv
    categories.json  budgets.json  debts.json  debt-payments.json
    savings-goals.json  recurring-bills.json  import-review.json  reports/

Two operating modes, no silent behavior:

* Inline mode: pass ``{"workspace": {...}}``; the updated workspace is
  returned in the result. Nothing is written anywhere.
* File mode: pass ``{"workspace_dir": "<dir>"}``; files are loaded,
  validated, operated on, and saved atomically (tmp + rename, manifest
  last) with a backup kept. Requires host filesystem access.

Money uses Decimal throughout (see money.py); amounts are stored as
decimal strings. Every record keeps its own ``currency`` code and
currencies are never converted or mixed.

Standard library only. No network access.
"""

from __future__ import annotations

import csv
import io
import json
import os
import re
import uuid
from copy import deepcopy
from datetime import date, datetime, timezone
from typing import Any

from .money import (
    FinanceError,
    RoundingConfig,
    ValidationError,
    parse_amount,
    quantize,
    to_str,
)

__all__ = [
    "SCHEMA_VERSION",
    "WORKSPACE_FILES",
    "StaleWorkspaceError",
    "CorruptWorkspaceError",
    "ConfirmationRequiredError",
    "UnsupportedSchemaError",
    "NotFoundError",
    "LEDGER_COMMANDS",
    "init_workspace",
    "validate_workspace",
    "load_workspace",
    "save_workspace",
    "execute",
]

SCHEMA_VERSION = 1

WORKSPACE_FILES = (
    "manifest.json",
    "profile.json",
    "accounts.json",
    "transactions.csv",
    "categories.json",
    "budgets.json",
    "debts.json",
    "debt-payments.json",
    "savings-goals.json",
    "recurring-bills.json",
    "import-review.json",
)

TX_CSV_COLUMNS = (
    "id", "type", "date", "description", "amount", "currency",
    "account_id", "from_account_id", "to_account_id", "category_id",
    "debt_id", "notes", "created_at",
)

TX_TYPES = ("income", "expense", "transfer")

MAX_TRANSACTIONS = 20000
MAX_FILE_BYTES = 5 * 1024 * 1024
MAX_CELL_CHARS = 2000
MAX_HISTORY = 50
MAX_BACKUPS = 5

_DATE_RE = re.compile(r"^(\d{4})-(\d{2})-(\d{2})$")
_PERIOD_RE = re.compile(r"^(\d{4})-(0[1-9]|1[0-2])$")
_CURRENCY_RE = re.compile(r"^[A-Za-z]{3}$")
_REPORT_NAME_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9_-]{0,63}$")


class StaleWorkspaceError(FinanceError):
    code = "stale_workspace"


class CorruptWorkspaceError(FinanceError):
    code = "corrupt_workspace"


class ConfirmationRequiredError(FinanceError):
    code = "confirmation_required"


class UnsupportedSchemaError(FinanceError):
    code = "unsupported_schema"


class NotFoundError(FinanceError):
    code = "not_found"


def _utcnow() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def _new_id() -> str:
    return uuid.uuid4().hex


def _check_id(value: Any, *, name: str) -> str:
    if not isinstance(value, str) or not value.strip() or len(value) > 64:
        raise ValidationError(f"{name} must be a non-empty string (<=64 chars).")
    return value.strip()


def _check_text(value: Any, *, name: str, required: bool = False,
                max_len: int = MAX_CELL_CHARS) -> str:
    if value is None:
        if required:
            raise ValidationError(f"{name} is required.")
        return ""
    if not isinstance(value, str):
        raise ValidationError(f"{name} must be a string.")
    text = value.strip()
    if required and not text:
        raise ValidationError(f"{name} must not be blank.")
    if len(text) > max_len:
        raise ValidationError(f"{name} exceeds {max_len} characters.")
    return text


def _check_date(value: Any, *, name: str = "date") -> str:
    if not isinstance(value, str):
        raise ValidationError(f"{name} must be a YYYY-MM-DD string.")
    match = _DATE_RE.match(value.strip())
    if not match:
        raise ValidationError(f"{name} must be YYYY-MM-DD, got {value!r}.")
    year, month, day = (int(part) for part in match.groups())
    try:
        date(year, month, day)
    except ValueError:
        raise ValidationError(f"{name} is not a real calendar date: {value!r}.")
    return value.strip()


def _check_period(value: Any) -> str:
    if not isinstance(value, str) or not _PERIOD_RE.match(value.strip()):
        raise ValidationError(f"period must be YYYY-MM, got {value!r}.")
    return value.strip()


def _check_currency(value: Any, *, name: str = "currency") -> str:
    if not isinstance(value, str) or not _CURRENCY_RE.match(value.strip()):
        raise ValidationError(
            f"{name} must be a 3-letter ISO code such as USD, got {value!r}.")
    return value.strip().upper()


def _is_mapping(value: Any, *, name: str) -> dict:
    if not isinstance(value, dict):
        raise ValidationError(f"{name} must be an object.")
    return value


def _guard_cell(text: str) -> str:
    """Neutralize spreadsheet formula injection (CWE-1236)."""
    if text and (text[0] in "=+-@\t\r\n" or text[0] in "＝＋－＠"):
        return "'" + text
    return text


def _unguard_cell(text: str) -> str:
    if (len(text) >= 2 and text[0] == "'"
            and (text[1] in "=+-@\t\r\n" or text[1] in "＝＋－＠")):
        return text[1:]
    return text


def _norm_desc(text: str) -> str:
    return " ".join(text.lower().split())[:40]


def _fingerprint(tx: dict) -> tuple:
    return (
        tx.get("date", ""),
        str(tx.get("amount", "")),
        tx.get("currency", ""),
        tx.get("account_id", "") or tx.get("from_account_id", ""),
        _norm_desc(tx.get("description", "")),
    )


def blank_workspace(profile: dict | None = None) -> dict:
    """Build a fresh in-memory workspace (schema v1, revision 0)."""
    now = _utcnow()
    home = "USD"
    if profile:
        profile = _is_mapping(profile, name="profile")
        if profile.get("home_currency") is not None:
            home = _check_currency(profile.get("home_currency"),
                                   name="home_currency")
    return {
        "schema_version": SCHEMA_VERSION,
        "revision": 0,
        "created_at": now,
        "updated_at": now,
        "profile": {
            "display_name": _check_text((profile or {}).get("display_name"),
                                       name="display_name"),
            "home_currency": home,
            "country": _check_text((profile or {}).get("country"),
                                   name="country"),
        },
        "accounts": [],
        "transactions": [],
        "categories": [],
        "budgets": [],
        "debts": [],
        "debt_payments": [],
        "savings_goals": [],
        "recurring_bills": [],
        "import_review": [],
        "history": [],
    }


def _require_list(ws: dict, key: str) -> list:
    value = ws.get(key)
    if not isinstance(value, list):
        raise ValidationError(f"workspace.{key} must be a list.")
    return value


def _index(records: list, *, name: str) -> dict:
    index = {}
    for pos, record in enumerate(records):
        if not isinstance(record, dict):
            raise ValidationError(f"{name}[{pos}] must be an object.")
        rid = record.get("id")
        if not isinstance(rid, str) or not rid.strip():
            raise ValidationError(f"{name}[{pos}] is missing a string id.")
        if rid in index:
            raise ValidationError(f"Duplicate {name} id {rid!r}.")
        index[rid] = record
    return index


def _validate_account(record: dict, pos: int) -> None:
    _check_text(record.get("name"), name=f"accounts[{pos}].name",
                required=True, max_len=120)
    _check_currency(record.get("currency"), name=f"accounts[{pos}].currency")
    parse_amount(record.get("opening_balance", "0"),
                 name=f"accounts[{pos}].opening_balance",
                 allow_negative=True)
    atype = record.get("type", "cash")
    if atype not in ("cash", "bank", "card", "wallet", "other"):
        raise ValidationError(
            f"accounts[{pos}].type must be cash/bank/card/wallet/other.")


def _validate_transaction(record: dict, pos: int, *, accounts: set,
                          categories: set, debts: set) -> None:
    prefix = f"transactions[{pos}]"
    ttype = record.get("type")
    if ttype not in TX_TYPES:
        raise ValidationError(f"{prefix}.type must be one of {list(TX_TYPES)}.")
    _check_date(record.get("date"), name=f"{prefix}.date")
    _check_currency(record.get("currency"), name=f"{prefix}.currency")
    amount = parse_amount(record.get("amount"), name=f"{prefix}.amount")
    if amount <= 0:
        raise ValidationError(f"{prefix}.amount must be greater than zero.")
    _check_text(record.get("description"), name=f"{prefix}.description",
                required=True)
    if ttype == "transfer":
        src = record.get("from_account_id")
        dst = record.get("to_account_id")
        if not src or not dst:
            raise ValidationError(
                f"{prefix}: transfers need from_account_id and to_account_id.")
        if src == dst:
            raise ValidationError(
                f"{prefix}: transfer source and destination differ.")
        for key, acc in (("from_account_id", src), ("to_account_id", dst)):
            if acc not in accounts:
                raise ValidationError(
                    f"{prefix}.{key} references unknown account {acc!r}.")
        if record.get("account_id"):
            raise ValidationError(
                f"{prefix}: transfers use from/to legs, not account_id.")
    else:
        acc = record.get("account_id")
        if not acc or acc not in accounts:
            raise ValidationError(
                f"{prefix}.account_id references unknown account {acc!r}.")
        if record.get("from_account_id") or record.get("to_account_id"):
            raise ValidationError(
                f"{prefix}: only transfers use from/to legs.")
    cat = record.get("category_id")
    if cat and cat not in categories:
        raise ValidationError(
            f"{prefix}.category_id references unknown category {cat!r}.")
    debt_id = record.get("debt_id")
    if debt_id and debt_id not in debts:
        raise ValidationError(
            f"{prefix}.debt_id references unknown debt {debt_id!r}.")
    if debt_id and ttype != "expense":
        raise ValidationError(
            f"{prefix}: only expense transactions link to a debt.")


def _validate_debt(record: dict, pos: int) -> None:
    prefix = f"debts[{pos}]"
    _check_text(record.get("name"), name=f"{prefix}.name",
                required=True, max_len=120)
    _check_currency(record.get("currency"), name=f"{prefix}.currency")
    parse_amount(record.get("balance", "0"), name=f"{prefix}.balance")
    if record.get("apr") is not None:
        apr = parse_amount(record.get("apr"), name=f"{prefix}.apr")
        if apr > 5:
            raise ValidationError(f"{prefix}.apr looks like a percent; "
                                  "use a decimal fraction (0.1999).")
    if record.get("minimum_payment") is not None:
        parse_amount(record.get("minimum_payment"),
                     name=f"{prefix}.minimum_payment")


def validate_workspace(ws: dict) -> list:
    """Return a list of human-readable problems (empty == valid)."""
    problems: list[str] = []
    if not isinstance(ws, dict):
        return ["workspace must be an object."]
    version = ws.get("schema_version")
    if version != SCHEMA_VERSION:
        return [f"schema_version must be {SCHEMA_VERSION}, got {version!r}."]
    for key in ("accounts", "transactions", "categories", "budgets",
                "debts", "debt_payments", "savings_goals",
                "recurring_bills", "import_review", "history"):
        if key not in ws or not isinstance(ws[key], list):
            problems.append(f"workspace.{key} must be a list.")
    if problems:
        return problems
    if len(ws["transactions"]) > MAX_TRANSACTIONS:
        problems.append(
            f"transactions exceed the {MAX_TRANSACTIONS} record limit.")
    ids: dict[str, set] = {}
    for key in ("accounts", "categories", "debts"):
        try:
            ids[key] = set(_index(ws[key], name=key))
        except ValidationError as exc:
            problems.append(exc.message)
            ids[key] = set()
    try:
        tx_ids = set(_index(ws["transactions"], name="transactions"))
    except ValidationError as exc:
        problems.append(exc.message)
        tx_ids = set()
    for pos, record in enumerate(ws["accounts"]):
        try:
            _validate_account(record, pos)
        except ValidationError as exc:
            problems.append(exc.message)
    for pos, record in enumerate(ws["transactions"]):
        if not isinstance(record, dict) or not record.get("id"):
            continue
        try:
            _validate_transaction(record, pos, accounts=ids["accounts"],
                                  categories=ids["categories"],
                                  debts=ids["debts"])
        except ValidationError as exc:
            problems.append(exc.message)
    for pos, record in enumerate(ws["debts"]):
        try:
            _validate_debt(record, pos)
        except ValidationError as exc:
            problems.append(exc.message)
    for key in ("budgets", "savings_goals", "recurring_bills",
                "debt_payments", "categories"):
        for pos, record in enumerate(ws[key]):
            if not isinstance(record, dict) or not record.get("id"):
                problems.append(f"{key}[{pos}] must be an object with an id.")
    for pos, payment in enumerate(ws["debt_payments"]):
        if not isinstance(payment, dict):
            continue
        if payment.get("debt_id") not in ids["debts"]:
            problems.append(
                f"debt_payments[{pos}] references unknown debt "
                f"{payment.get('debt_id')!r}.")
        linked = payment.get("transaction_id")
        if linked and linked not in tx_ids:
            problems.append(
                f"debt_payments[{pos}] references unknown transaction "
                f"{linked!r}.")
    return problems


def _touch(ws: dict, operation: str, summary: str) -> None:
    ws["revision"] = int(ws.get("revision", 0)) + 1
    ws["updated_at"] = _utcnow()
    history = ws.setdefault("history", [])
    history.append({"revision": ws["revision"], "at": ws["updated_at"],
                    "operation": operation, "summary": summary[:200]})
    del history[:-MAX_HISTORY]


def init_workspace(params: dict) -> tuple:
    """Create a new workspace (in-memory; file mode saves it too)."""
    ws = blank_workspace(params.get("profile"))
    assumptions = ["Schema v1 workspace. Revision starts at 0; "
                   "the first mutating op moves it to 1."]
    for account in params.get("accounts", []) or []:
        _add_account(ws, _is_mapping(account, name="accounts[]"))
    for category in params.get("categories", []) or []:
        _add_category(ws, _is_mapping(category, name="categories[]"))
    problems = validate_workspace(ws)
    if problems:
        raise ValidationError("; ".join(problems))
    return ws, {"accounts": len(ws["accounts"]),
                "categories": len(ws["categories"])}, assumptions


def _add_account(ws: dict, params: dict) -> dict:
    record = {
        "id": params.get("id") or _new_id(),
        "name": _check_text(params.get("name"), name="name",
                            required=True, max_len=120),
        "type": params.get("type", "cash"),
        "currency": _check_currency(params.get("currency")),
        "opening_balance": to_str(quantize(parse_amount(
            params.get("opening_balance", "0"), name="opening_balance",
            allow_negative=True))),
        "archived": bool(params.get("archived", False)),
        "created_at": _utcnow(),
    }
    if record["type"] not in ("cash", "bank", "card", "wallet", "other"):
        raise ValidationError("type must be cash/bank/card/wallet/other.")
    known = {a["id"] for a in ws["accounts"] if isinstance(a, dict)}
    if record["id"] in known:
        raise ValidationError(f"Account id {record['id']!r} already exists.")
    ws["accounts"].append(record)
    return record


def _add_category(ws: dict, params: dict) -> dict:
    record = {
        "id": params.get("id") or _new_id(),
        "name": _check_text(params.get("name"), name="name",
                            required=True, max_len=120),
        "kind": params.get("kind", "expense"),
        "created_at": _utcnow(),
    }
    if record["kind"] not in ("income", "expense"):
        raise ValidationError("kind must be income or expense.")
    known = {c["id"] for c in ws["categories"] if isinstance(c, dict)}
    if record["id"] in known:
        raise ValidationError(f"Category id {record['id']!r} already exists.")
    ws["categories"].append(record)
    return record


def _build_transaction(ws: dict, ttype: str, params: dict) -> dict:
    accounts = {a["id"] for a in ws["accounts"] if isinstance(a, dict)}
    categories = {c["id"] for c in ws["categories"] if isinstance(c, dict)}
    debts = {d["id"] for d in ws["debts"] if isinstance(d, dict)}
    record = {
        "id": params.get("id") or _new_id(),
        "type": ttype,
        "date": _check_date(params.get("date")),
        "description": _check_text(params.get("description"),
                                   name="description", required=True),
        "amount": to_str(quantize(parse_amount(params.get("amount"),
                                               name="amount"))),
        "currency": _check_currency(params.get("currency")),
        "account_id": params.get("account_id") or "",
        "from_account_id": params.get("from_account_id") or "",
        "to_account_id": params.get("to_account_id") or "",
        "category_id": params.get("category_id") or "",
        "debt_id": params.get("debt_id") or "",
        "notes": _check_text(params.get("notes"), name="notes"),
        "created_at": _utcnow(),
    }
    if ttype == "transfer":
        record["account_id"] = ""
        record["category_id"] = ""
        record["debt_id"] = ""
    _validate_transaction(record, len(ws["transactions"]),
                          accounts=accounts, categories=categories,
                          debts=debts)
    return record


def _insert_transaction(ws: dict, record: dict) -> tuple:
    """Insert with idempotency: a repeated id returns the original."""
    for existing in ws["transactions"]:
        if isinstance(existing, dict) and existing.get("id") == record["id"]:
            return existing, True
    if len(ws["transactions"]) >= MAX_TRANSACTIONS:
        raise ValidationError(
            f"Transaction limit ({MAX_TRANSACTIONS}) reached.")
    ws["transactions"].append(record)
    return record, False


def add_income(params: dict, ws: dict) -> tuple:
    record = _build_transaction(ws, "income", params)
    return _insert_transaction(ws, record)


def add_expense(params: dict, ws: dict) -> tuple:
    record = _build_transaction(ws, "expense", params)
    return _insert_transaction(ws, record)


def add_transfer(params: dict, ws: dict) -> tuple:
    record = _build_transaction(ws, "transfer", params)
    return _insert_transaction(ws, record)


def update_transaction(params: dict, ws: dict) -> dict:
    tid = _check_id(params.get("id"), name="id")
    fields = _is_mapping(params.get("fields", {}), name="fields")
    allowed = {"date", "description", "amount", "currency", "account_id",
               "from_account_id", "to_account_id", "category_id", "notes"}
    unknown = sorted(set(fields) - allowed)
    if unknown:
        raise ValidationError(f"Unknown update fields: {unknown}.")
    if "amount" in fields:
        fields = dict(fields)
        fields["amount"] = to_str(quantize(parse_amount(
            fields["amount"], name="fields.amount")))
    if "date" in fields:
        fields = dict(fields)
        fields["date"] = _check_date(fields["date"], name="fields.date")
    if "currency" in fields:
        fields = dict(fields)
        fields["currency"] = _check_currency(fields["currency"],
                                             name="fields.currency")
    for pos, existing in enumerate(ws["transactions"]):
        if isinstance(existing, dict) and existing.get("id") == tid:
            merged = dict(existing)
            merged.update(fields)
            accounts = {a["id"] for a in ws["accounts"]
                        if isinstance(a, dict)}
            categories = {c["id"] for c in ws["categories"]
                          if isinstance(c, dict)}
            debts = {d["id"] for d in ws["debts"] if isinstance(d, dict)}
            _validate_transaction(merged, pos, accounts=accounts,
                                  categories=categories, debts=debts)
            ws["transactions"][pos] = merged
            return merged
    raise NotFoundError(f"No transaction with id {tid!r}.")


def delete_transaction(params: dict, ws: dict) -> dict:
    if params.get("confirm") is not True:
        raise ConfirmationRequiredError(
            "Deleting a transaction needs explicit confirmation: "
            'pass {"confirm": true}.')
    tid = _check_id(params.get("id"), name="id")
    for pos, existing in enumerate(ws["transactions"]):
        if isinstance(existing, dict) and existing.get("id") == tid:
            return ws["transactions"].pop(pos)
    raise NotFoundError(f"No transaction with id {tid!r}.")


def create_budget(params: dict, ws: dict) -> tuple:
    categories = {c["id"] for c in ws["categories"] if isinstance(c, dict)}
    record = {
        "id": params.get("id") or _new_id(),
        "name": _check_text(params.get("name"), name="name",
                            required=True, max_len=120),
        "period": _check_period(params.get("period")) if params.get("period")
        else "",
        "currency": _check_currency(params.get("currency")),
        "lines": [],
        "created_at": _utcnow(),
    }
    for pos, line in enumerate(params.get("lines", []) or []):
        line = _is_mapping(line, name=f"lines[{pos}]")
        category_id = line.get("category_id", "")
        if category_id and category_id not in categories:
            raise ValidationError(
                f"lines[{pos}].category_id references unknown category "
                f"{category_id!r}.")
        record["lines"].append({
            "category_id": category_id,
            "label": _check_text(line.get("label"), name=f"lines[{pos}].label",
                                 required=True, max_len=120),
            "planned": to_str(quantize(parse_amount(
                line.get("planned", "0"), name=f"lines[{pos}].planned"))),
        })
    for existing in ws["budgets"]:
        if isinstance(existing, dict) and existing.get("id") == record["id"]:
            return existing, True
    ws["budgets"].append(record)
    return record, False


def record_debt_payment(params: dict, ws: dict) -> tuple:
    """Record a debt payment: one payment log + one linked expense leg.

    The expense leg keeps account balances and cash flow correct; the
    payment log keeps the debt balance correct. Never add the two
    together — they describe the same money from two sides.
    """
    debt_id = _check_id(params.get("debt_id"), name="debt_id")
    debt = next((d for d in ws["debts"]
                 if isinstance(d, dict) and d.get("id") == debt_id), None)
    if debt is None:
        raise NotFoundError(f"No debt with id {debt_id!r}.")
    tx_params = dict(params)
    tx_params["debt_id"] = debt_id
    tx_params["currency"] = debt.get("currency")
    record, duplicate = _insert_transaction(
        ws, _build_transaction(ws, "expense", tx_params))
    if duplicate:
        payment = next((p for p in ws["debt_payments"]
                        if isinstance(p, dict)
                        and p.get("transaction_id") == record["id"]), None)
        return record, payment or {}, True
    amount = parse_amount(record["amount"], name="amount")
    balance = parse_amount(debt.get("balance", "0"), name="debts.balance")
    debt["balance"] = to_str(quantize(max(balance - amount,
                                           parse_amount("0", name="x"))))
    payment = {
        "id": params.get("payment_id") or _new_id(),
        "debt_id": debt_id,
        "transaction_id": record["id"],
        "date": record["date"],
        "amount": record["amount"],
        "currency": record["currency"],
        "created_at": _utcnow(),
    }
    ws["debt_payments"].append(payment)
    return record, payment, False


def update_goal(params: dict, ws: dict) -> tuple:
    """Create or update a savings goal (no auto money movement)."""
    gid = params.get("id")
    if gid is not None:
        goal = next((g for g in ws["savings_goals"]
                     if isinstance(g, dict) and g.get("id") == gid), None)
        if goal is None:
            raise NotFoundError(f"No savings goal with id {gid!r}.")
    else:
        goal = {
            "id": _new_id(),
            "name": _check_text(params.get("name"), name="name",
                                required=True, max_len=120),
            "currency": _check_currency(params.get("currency")),
            "target_amount": "0",
            "current_amount": "0",
            "target_date": "",
            "created_at": _utcnow(),
        }
        ws["savings_goals"].append(goal)
    if params.get("target_amount") is not None:
        goal["target_amount"] = to_str(quantize(parse_amount(
            params.get("target_amount"), name="target_amount")))
    if params.get("current_amount") is not None:
        goal["current_amount"] = to_str(quantize(parse_amount(
            params.get("current_amount"), name="current_amount")))
    if params.get("contribution") is not None:
        delta = parse_amount(params.get("contribution"), name="contribution")
        current = parse_amount(goal.get("current_amount", "0"),
                               name="current_amount")
        goal["current_amount"] = to_str(quantize(current + delta))
    if params.get("target_date") is not None:
        goal["target_date"] = _check_date(params.get("target_date"),
                                          name="target_date")
    if params.get("name") is not None and gid is not None:
        goal["name"] = _check_text(params.get("name"), name="name",
                                   required=True, max_len=120)
    return goal, gid is None


def account_balances(ws: dict) -> dict:
    """Per-account computed balances, grouped per currency.

    Balance = opening + income - expenses - transfers_out + transfers_in.
    Transfers never touch income/expense totals; debt-payment expense legs
    reduce the account exactly once.
    """
    balances: dict[str, dict] = {}
    for account in ws["accounts"]:
        if not isinstance(account, dict):
            continue
        code = account.get("currency", "")
        balances[account["id"]] = {
            "account_id": account["id"],
            "name": account.get("name", ""),
            "currency": code,
            "computed": parse_amount(account.get("opening_balance", "0"),
                                     name="opening_balance",
                                     allow_negative=True),
        }
    for tx in ws["transactions"]:
        if not isinstance(tx, dict):
            continue
        amount = parse_amount(tx.get("amount", "0"), name="amount")
        if tx.get("type") == "income":
            slot = balances.get(tx.get("account_id", ""))
            if slot is not None:
                slot["computed"] += amount
        elif tx.get("type") == "expense":
            slot = balances.get(tx.get("account_id", ""))
            if slot is not None:
                slot["computed"] -= amount
        elif tx.get("type") == "transfer":
            src = balances.get(tx.get("from_account_id", ""))
            dst = balances.get(tx.get("to_account_id", ""))
            if src is not None:
                src["computed"] -= amount
            if dst is not None:
                dst["computed"] += amount
    result = []
    for slot in balances.values():
        result.append({
            "account_id": slot["account_id"],
            "name": slot["name"],
            "currency": slot["currency"],
            "balance": to_str(quantize(slot["computed"])),
        })
    result.sort(key=lambda row: row["name"].lower())
    return {"accounts": result}


def reconcile(ws: dict, snapshots: list | None = None) -> dict:
    """Compare computed balances against statement snapshots.

    ``snapshots`` is [{account_id, balance, as_of}]. Without snapshots the
    check still reports orphan references (transactions pointing at
    accounts, categories, or debts that no longer exist).
    """
    computed = {row["account_id"]: row
                for row in account_balances(ws)["accounts"]}
    matched, differences, issues = [], [], []
    accounts = {a["id"] for a in ws["accounts"] if isinstance(a, dict)}
    categories = {c["id"] for c in ws["categories"] if isinstance(c, dict)}
    debts = {d["id"] for d in ws["debts"] if isinstance(d, dict)}
    for tx in ws["transactions"]:
        if not isinstance(tx, dict):
            continue
        refs = [("account_id", accounts), ("category_id", categories),
                ("debt_id", debts), ("from_account_id", accounts),
                ("to_account_id", accounts)]
        for key, known in refs:
            value = tx.get(key)
            if value and value not in known:
                issues.append({"transaction_id": tx.get("id"),
                               "field": key, "missing_ref": value})
    for snap in snapshots or []:
        snap = _is_mapping(snap, name="snapshots[]")
        acc = snap.get("account_id", "")
        row = computed.get(acc)
        if row is None:
            differences.append({"account_id": acc, "status": "unknown_account",
                                "as_of": snap.get("as_of", "")})
            continue
        expected = parse_amount(snap.get("balance"), name="snapshot.balance",
                                allow_negative=True)
        actual = parse_amount(row["balance"], name="computed",
                              allow_negative=True)
        entry = {"account_id": acc, "name": row["name"],
                 "currency": row["currency"],
                 "computed": row["balance"],
                 "statement": to_str(quantize(expected)),
                 "difference": to_str(quantize(actual - expected)),
                 "as_of": snap.get("as_of", "")}
        if actual == quantize(expected):
            entry["status"] = "matched"
            matched.append(entry)
        else:
            entry["status"] = "differs"
            differences.append(entry)
    return {"matched": matched, "differences": differences,
            "orphan_issues": issues,
            "clean": not differences and not issues}


def find_duplicates(ws: dict) -> dict:
    """Group transactions sharing a fingerprint (date/amount/currency/
    account/description). Groups of size >= 2 are potential duplicates."""
    groups: dict[tuple, list] = {}
    for tx in ws["transactions"]:
        if not isinstance(tx, dict):
            continue
        groups.setdefault(_fingerprint(tx), []).append(tx.get("id"))
    return {"groups": [{"fingerprint": list(key), "transaction_ids": ids}
                       for key, ids in sorted(groups.items(),
                                              key=lambda kv: str(kv[0]))
                       if len(ids) >= 2]}


def monthly_report(ws: dict, period: str) -> dict:
    """Income, spending, transfers, budgets, and savings rate for YYYY-MM."""
    period = _check_period(period)
    income: dict[str, Any] = {}
    expenses: dict[str, Any] = {}
    transfers: dict[str, Any] = {}
    debt_paid: dict[str, Any] = {}
    by_category: dict[str, dict] = {}
    names = {c["id"]: c.get("name", "") for c in ws["categories"]
             if isinstance(c, dict)}
    count_in = count_out = count_tx = 0
    for tx in ws["transactions"]:
        if not isinstance(tx, dict):
            continue
        if not str(tx.get("date", "")).startswith(period):
            continue
        amount = parse_amount(tx.get("amount", "0"), name="amount")
        code = tx.get("currency", "")
        if tx.get("type") == "income":
            income[code] = income.get(code, parse_amount("0", name="x")) \
                + amount
            count_in += 1
        elif tx.get("type") == "expense":
            expenses[code] = expenses.get(code, parse_amount("0", name="x")) \
                + amount
            count_out += 1
            if tx.get("debt_id"):
                debt_paid[code] = debt_paid.get(
                    code, parse_amount("0", name="x")) + amount
            label = names.get(tx.get("category_id", ""), "Uncategorized")
            slot = by_category.setdefault(
                label, {"label": label, "currency": code,
                        "total": parse_amount("0", name="x"), "count": 0})
            slot["total"] += amount
            slot["count"] += 1
        elif tx.get("type") == "transfer":
            transfers[code] = transfers.get(code, parse_amount("0", name="x")) \
                + amount
            count_tx += 1
    money = lambda m: {code: to_str(quantize(total))
                       for code, total in sorted(m.items())}
    cats = [{"label": slot["label"], "currency": slot["currency"],
             "total": to_str(quantize(slot["total"])), "count": slot["count"]}
            for slot in sorted(by_category.values(),
                               key=lambda s: s["total"], reverse=True)]
    budgets = []
    for budget in ws["budgets"]:
        if not isinstance(budget, dict):
            continue
        if budget.get("period") and budget.get("period") != period:
            continue
        for line in budget.get("lines", []) or []:
            if not isinstance(line, dict):
                continue
            label = line.get("label", "")
            spent = next((c["total"] for c in cats
                          if c["label"] == label), "0.00")
            planned = parse_amount(line.get("planned", "0"), name="planned")
            used = parse_amount(spent, name="spent")
            budgets.append({
                "budget": budget.get("name", ""), "label": label,
                "planned": to_str(quantize(planned)),
                "spent": to_str(quantize(used)),
                "remaining": to_str(quantize(planned - used)),
                "over": bool(planned > 0 and used > planned),
            })
    rates = {}
    for code in sorted(set(income) | set(expenses)):
        earned = income.get(code, parse_amount("0", name="x"))
        spent_all = expenses.get(code, parse_amount("0", name="x"))
        if earned > 0:
            rates[code] = to_str(quantize(
                (earned - spent_all) / earned,
                RoundingConfig(mode="HALF_UP", places=4)))
    return {"period": period, "income": money(income),
            "expenses": money(expenses), "transfers": money(transfers),
            "debt_payments": money(debt_paid), "by_category": cats,
            "budgets": budgets, "savings_rate": rates,
            "counts": {"income": count_in, "expenses": count_out,
                       "transfers": count_tx}}


def export_bundle(ws: dict) -> dict:
    """Export the whole workspace as one portable JSON-able bundle."""
    bundle = deepcopy(ws)
    bundle["exported_at"] = _utcnow()
    bundle["exporter"] = "personal-finance-skills ledger v1"
    return bundle


def export_ledger_csv(ws: dict) -> str:
    """Export transactions in the Hunter Vault report layout.

    Columns: Date, Type, Description, Amount, Currency. Income is
    positive; expenses negative; transfers exported as two legs is
    NOT done — transfers are listed once with type ``transfer`` and a
    positive amount so imports never double-count them.
    """
    output = io.StringIO()
    writer = csv.writer(output, lineterminator="\n")
    writer.writerow(["Date", "Type", "Description", "Amount", "Currency"])
    for tx in sorted(ws["transactions"],
                     key=lambda t: (t.get("date", ""), t.get("id", ""))
                     if isinstance(t, dict) else ("", "")):
        if not isinstance(tx, dict):
            continue
        amount = parse_amount(tx.get("amount", "0"), name="amount")
        if tx.get("type") == "expense":
            shown = to_str(quantize(-amount))
        else:
            shown = to_str(quantize(amount))
        writer.writerow([
            tx.get("date", ""), tx.get("type", ""),
            _guard_cell(tx.get("description", "")), shown,
            tx.get("currency", ""),
        ])
    return output.getvalue()


HV_CSV_HEADER = ["Date", "Type", "Description", "Amount", "Currency"]


def _parse_csv_text(csv_text: Any) -> tuple:
    if not isinstance(csv_text, str) or not csv_text.strip():
        raise ValidationError("csv_text must be a non-empty string.")
    if len(csv_text.encode("utf-8")) > MAX_FILE_BYTES:
        raise ValidationError(
            f"CSV exceeds the {MAX_FILE_BYTES} byte limit.")
    try:
        rows = list(csv.reader(io.StringIO(csv_text)))
    except csv.Error as exc:
        raise ValidationError(f"CSV parse error: {exc}.")
    if not rows or not any(cell.strip() for cell in rows[0]):
        raise ValidationError("CSV has no header row.")
    return [cell.strip() for cell in rows[0]], rows[1:]


def _convert_date(raw: str, style: str, *, row_no: int) -> str:
    raw = raw.strip()
    if style in ("ISO", "iso", ""):
        try:
            return _check_date(raw, name=f"row {row_no} date")
        except ValidationError:
            raise ValidationError(
                f"Row {row_no}: date {raw!r} is not YYYY-MM-DD.")
    parts = re.split(r"[/.\-]", raw)
    if len(parts) != 3:
        raise ValidationError(f"Row {row_no}: date {raw!r} is not parseable.")
    try:
        first, second, year = (int(part) for part in parts)
    except ValueError:
        raise ValidationError(f"Row {row_no}: date {raw!r} is not parseable.")
    if year < 100:
        year += 2000
    month, day = (first, second) if style == "MDY" else (second, first)
    try:
        return date(year, month, day).isoformat()
    except ValueError:
        raise ValidationError(
            f"Row {row_no}: date {raw!r} is not a real calendar date.")


def import_csv_table(params: dict, ws: dict) -> tuple:
    """Normalize a CSV export into the import-review queue (no commit).

    Auto-detects the Hunter Vault report layout
    (Date,Type,Description,Amount,Currency, signed amounts). Otherwise a
    ``mapping`` of {date, description, amount | debit+credit, currency?,
    type?} column names plus ``defaults`` is required. Every produced item
    is marked ready / needs_review / duplicate with reasons; nothing is
    written to transactions until commit_import approves it.
    """
    header, rows = _parse_csv_text(params.get("csv_text"))
    accounts = {a["id"]: a for a in ws["accounts"] if isinstance(a, dict)}
    by_name = {str(a.get("name", "")).strip().lower(): aid
               for aid, a in accounts.items()}
    existing = {_fingerprint(tx) for tx in ws["transactions"]
                if isinstance(tx, dict)}
    batch_id = _new_id()
    style = params.get("date_format", "ISO")
    if style not in ("ISO", "MDY", "DMY"):
        raise ValidationError("date_format must be ISO, MDY, or DMY.")
    items = []
    if header == HV_CSV_HEADER:
        mapping = {"date": "Date", "type": "Type",
                   "description": "Description", "amount": "Amount",
                   "currency": "Currency"}
        hv_mode = True
    else:
        raw_mapping = _is_mapping(params.get("mapping"), name="mapping")
        mapping = {key: str(raw_mapping.get(key, "") or "")
                   for key in ("date", "description", "amount", "debit",
                               "credit", "currency", "type", "account")}
        if not mapping["date"] or not mapping["description"]:
            raise ValidationError(
                "mapping needs at least date and description columns.")
        if not mapping["amount"] and not (
                mapping["debit"] and mapping["credit"]):
            raise ValidationError(
                "mapping needs an amount column or a debit+credit pair.")
        missing = [label for label in mapping.values()
                   if label and label not in header]
        if missing:
            raise ValidationError(
                f"Mapping columns not in CSV header: {missing}.")
        hv_mode = False
    defaults = _is_mapping(params.get("defaults", {}), name="defaults")
    if len(rows) > MAX_TRANSACTIONS:
        raise ValidationError(
            f"CSV has {len(rows)} rows; the limit is {MAX_TRANSACTIONS}.")
    for pos, row in enumerate(rows, start=2):
        if not any(cell.strip() for cell in row):
            continue
        cells = {name: (row[header.index(name)]
                        if name in header and header.index(name) < len(row)
                        else "")
                 for name in header}
        reasons: list[str] = []
        try:
            if hv_mode:
                kind = cells["Type"].strip().lower()
                if kind == "income":
                    ttype = "income"
                elif kind == "transfer":
                    reasons.append("HV transfer row kept as transfer; "
                                   "legs need review")
                    ttype = "transfer"
                else:
                    ttype = "expense"
                raw_amount = cells["Amount"].replace(",", "").strip()
                signed = parse_amount(raw_amount, name=f"row {pos} Amount",
                                      allow_negative=True)
                amount = to_str(quantize(abs(signed)))
                code = _check_currency(cells["Currency"],
                                       name=f"row {pos} Currency")
                if ttype == "income" and signed < 0:
                    reasons.append("signed amount contradicts income type")
                if ttype == "expense" and signed > 0:
                    reasons.append("signed amount contradicts expense type")
            else:
                ttype = str(cells.get(mapping["type"], "")
                            or defaults.get("type", "expense")
                            ).strip().lower()
                if ttype not in TX_TYPES:
                    reasons.append(f"unknown type {ttype!r}; set explicitly")
                    ttype = "expense"
                if mapping["amount"]:
                    raw_amount = cells[mapping["amount"]].replace(
                        ",", "").strip()
                    signed = parse_amount(raw_amount,
                                          name=f"row {pos} amount",
                                          allow_negative=True)
                    amount = to_str(quantize(abs(signed)))
                    if signed < 0 and ttype == "income":
                        reasons.append("negative amount on income row")
                    if signed > 0 and ttype == "expense" \
                            and defaults.get("signed_amounts"):
                        reasons.append("positive amount on expense row "
                                       "(signed layout?)")
                else:
                    debit = cells[mapping["debit"]].replace(",", "").strip()
                    credit = cells[mapping["credit"]].replace(",", "").strip()
                    debit_v = parse_amount(debit or "0",
                                           name=f"row {pos} debit") \
                        if debit else parse_amount("0", name="x")
                    credit_v = parse_amount(credit or "0",
                                            name=f"row {pos} credit") \
                        if credit else parse_amount("0", name="x")
                    if debit_v > 0 and credit_v > 0:
                        reasons.append("both debit and credit set; "
                                       "used debit as expense")
                    if debit_v > 0:
                        ttype, amount = "expense", to_str(quantize(debit_v))
                    elif credit_v > 0:
                        ttype, amount = "income", to_str(quantize(credit_v))
                    else:
                        raise ValidationError(
                            f"Row {pos}: debit and credit are both empty.")
                code_raw = cells.get(mapping["currency"], "") \
                    or defaults.get("currency", "")
                code = _check_currency(code_raw, name=f"row {pos} currency")
            day = _convert_date(cells[mapping["date"]], style, row_no=pos)
            description = _unguard_cell(
                cells[mapping["description"]]).strip()[:MAX_CELL_CHARS]
            if not description:
                raise ValidationError(f"Row {pos}: blank description.")
            item = {
                "review_id": _new_id(), "batch_id": batch_id, "row_no": pos,
                "type": ttype, "date": day, "description": description,
                "amount": amount, "currency": code,
                "account_id": "", "from_account_id": "", "to_account_id": "",
                "status": "ready", "reasons": reasons,
            }
            if ttype == "transfer":
                item["status"] = "needs_review"
                if "legs need review" not in " ".join(reasons):
                    reasons.append("transfer legs need review")
            else:
                wanted = (cells.get(mapping.get("account", ""), "")
                          if mapping.get("account") else "")
                wanted = (wanted or defaults.get("account_id", "") or
                          defaults.get("account", "")).strip()
                resolved = by_name.get(wanted.lower(), "")
                if wanted and not resolved and wanted in accounts:
                    resolved = wanted
                if resolved:
                    item["account_id"] = resolved
                else:
                    item["status"] = "needs_review"
                    reasons.append("account needs review: "
                                   f"{wanted or '(none given)'!r}")
            probe = {"date": day, "amount": amount, "currency": code,
                     "account_id": item["account_id"],
                     "from_account_id": item["from_account_id"],
                     "description": description}
            if _fingerprint(probe) in existing:
                item["status"] = "duplicate"
                reasons.append("matches an existing transaction")
        except ValidationError as exc:
            item = {"review_id": _new_id(), "batch_id": batch_id,
                    "row_no": pos, "status": "needs_review",
                    "reasons": [exc.message], "raw": row[:8]}
        items.append(item)
    ws["import_review"].extend(items)
    summary = {"batch_id": batch_id, "rows": len(rows),
               "imported": len(items),
               "ready": sum(1 for i in items if i["status"] == "ready"),
               "needs_review": sum(1 for i in items
                                   if i["status"] == "needs_review"),
               "duplicates": sum(1 for i in items
                                 if i["status"] == "duplicate"),
               "hunter_vault_layout": hv_mode}
    return items, summary


def commit_import(params: dict, ws: dict) -> tuple:
    """Move approved review items into transactions (idempotent)."""
    wanted = params.get("review_ids")
    if wanted is not None and not isinstance(wanted, list):
        raise ValidationError("review_ids must be a list.")
    approve = set(wanted) if wanted is not None else None
    overrides = _is_mapping(params.get("overrides", {}), name="overrides")
    committed, skipped = [], []
    remaining = []
    for item in ws["import_review"]:
        if not isinstance(item, dict):
            continue
        if approve is not None and item.get("review_id") not in approve:
            remaining.append(item)
            continue
        if item.get("status") == "duplicate" and not params.get(
                "include_duplicates"):
            skipped.append({"review_id": item.get("review_id"),
                            "reason": "duplicate (pass "
                                      "include_duplicates to force)"})
            remaining.append(item)
            continue
        if item.get("status") == "needs_review" and not params.get(
                "force_reviewed"):
            skipped.append({"review_id": item.get("review_id"),
                            "reason": "needs review (resolve or pass "
                                      "force_reviewed)"})
            remaining.append(item)
            continue
        patch = _is_mapping(overrides.get(item.get("review_id", ""), {}),
                            name="overrides[]")
        merged = dict(item)
        merged.update({key: patch[key] for key in
                       ("account_id", "from_account_id", "to_account_id",
                        "category_id", "type", "description")
                       if key in patch})
        tx_params = {
            "id": params.get("id_prefix", "") + item["review_id"]
            if params.get("id_prefix") else item["review_id"],
            "date": merged.get("date"), "description": merged.get(
                "description"),
            "amount": merged.get("amount"), "currency": merged.get(
                "currency"),
            "account_id": merged.get("account_id"),
            "from_account_id": merged.get("from_account_id"),
            "to_account_id": merged.get("to_account_id"),
            "category_id": merged.get("category_id", ""),
        }
        try:
            record = _build_transaction(ws, merged.get("type", "expense"),
                                       tx_params)
        except ValidationError as exc:
            skipped.append({"review_id": item.get("review_id"),
                            "reason": exc.message})
            remaining.append(item)
            continue
        record, duplicate = _insert_transaction(ws, record)
        committed.append({"review_id": item.get("review_id"),
                          "transaction_id": record["id"],
                          "duplicate": duplicate})
    ws["import_review"] = remaining
    return committed, {"committed": len(committed), "skipped": skipped,
                       "remaining": len(remaining)}


def migrate_bundle(bundle: dict) -> tuple:
    """Migrate an older (or bare) bundle to the current schema.

    Accepts schema v0 (``{"transactions": [...]}`` with bank-style rows)
    and v1 (validated as-is). Anything newer is rejected — never guess.
    """
    bundle = _is_mapping(bundle, name="bundle")
    version = bundle.get("schema_version", 0)
    if version == SCHEMA_VERSION:
        problems = validate_workspace(bundle)
        if problems:
            raise ValidationError("; ".join(problems))
        return deepcopy(bundle), {"from": 1, "to": 1, "moved": 0}
    if version != 0:
        raise UnsupportedSchemaError(
            f"Schema v{version} is newer than this engine (v{SCHEMA_VERSION}); "
            "upgrade the skill instead of guessing.")
    rows = bundle.get("transactions", [])
    if not isinstance(rows, list):
        raise ValidationError("v0 bundle transactions must be a list.")
    ws = blank_workspace(bundle.get("profile"))
    home = ws["profile"]["home_currency"]
    account = _add_account(ws, {"id": "migrated-default", "name": "Migrated",
                                "type": "other", "currency": home})
    moved = 0
    for pos, row in enumerate(rows):
        if not isinstance(row, dict):
            continue
        kind = str(row.get("type", "expense")).strip().lower()
        if kind not in ("income", "expense"):
            continue
        try:
            record = _build_transaction(ws, kind, {
                "date": row.get("date"), "description": row.get(
                    "description", f"migrated row {pos}"),
                "amount": row.get("amount"), "currency": row.get(
                    "currency", home),
                "account_id": account["id"]})
        except ValidationError:
            continue
        ws["transactions"].append(record)
        moved += 1
    problems = validate_workspace(ws)
    if problems:
        raise ValidationError("; ".join(problems))
    return ws, {"from": 0, "to": 1, "moved": moved}


JSON_FILE_KEYS = {
    "profile.json": "profile",
    "accounts.json": "accounts",
    "categories.json": "categories",
    "budgets.json": "budgets",
    "debts.json": "debts",
    "debt-payments.json": "debt_payments",
    "savings-goals.json": "savings_goals",
    "recurring-bills.json": "recurring_bills",
    "import-review.json": "import_review",
}


def _confine(base: str, *parts: str) -> str:
    root = os.path.realpath(base)
    target = os.path.realpath(os.path.join(base, *parts))
    if target != root and not target.startswith(root + os.sep):
        raise ValidationError("workspace path escapes its directory.")
    return target


def _read_limited(path: str, *, name: str) -> str:
    try:
        size = os.path.getsize(path)
    except OSError:
        raise CorruptWorkspaceError(f"{name} is missing or unreadable.")
    if size > MAX_FILE_BYTES:
        raise ValidationError(f"{name} exceeds the {MAX_FILE_BYTES} limit.")
    try:
        with open(path, "r", encoding="utf-8") as handle:
            return handle.read()
    except (OSError, UnicodeDecodeError) as exc:
        raise CorruptWorkspaceError(f"{name} cannot be read: {exc}.")


def serialize_workspace(ws: dict) -> dict:
    """Render a workspace as {filename: text} (manifest + data files)."""
    files = {}
    manifest = {
        "schema_version": ws.get("schema_version", SCHEMA_VERSION),
        "revision": ws.get("revision", 0),
        "created_at": ws.get("created_at", ""),
        "updated_at": ws.get("updated_at", ""),
        "history": ws.get("history", []),
    }
    files["manifest.json"] = json.dumps(manifest, indent=2) + "\n"
    for filename, key in JSON_FILE_KEYS.items():
        files[filename] = json.dumps(ws.get(key, []), indent=2) + "\n"
    output = io.StringIO()
    writer = csv.writer(output, lineterminator="\n")
    writer.writerow(list(TX_CSV_COLUMNS))
    for tx in ws.get("transactions", []) or []:
        if not isinstance(tx, dict):
            continue
        writer.writerow([
            _guard_cell(str(tx.get(column, ""))) if column in (
                "description", "notes") else str(tx.get(column, ""))
            for column in TX_CSV_COLUMNS
        ])
    files["transactions.csv"] = output.getvalue()
    return files


def deserialize_workspace(files: dict) -> dict:
    """Rebuild a workspace from {filename: text}; strict, no guessing."""
    try:
        manifest = json.loads(files.get("manifest.json", ""))
    except json.JSONDecodeError as exc:
        raise CorruptWorkspaceError(f"manifest.json is not valid JSON: {exc}.")
    if not isinstance(manifest, dict):
        raise CorruptWorkspaceError("manifest.json must be an object.")
    version = manifest.get("schema_version")
    if version != SCHEMA_VERSION:
        raise UnsupportedSchemaError(
            f"Workspace schema v{version}; this engine reads v{SCHEMA_VERSION}.")
    ws = {
        "schema_version": SCHEMA_VERSION,
        "revision": manifest.get("revision", 0),
        "created_at": manifest.get("created_at", ""),
        "updated_at": manifest.get("updated_at", ""),
        "history": manifest.get("history", []),
        "debt_payments": [],
        "transactions": [],
    }
    if not isinstance(ws["revision"], int) or ws["revision"] < 0:
        raise CorruptWorkspaceError("manifest revision is invalid.")
    for filename, key in JSON_FILE_KEYS.items():
        if filename == "profile.json":
            default: Any = {}
        else:
            default = []
        raw = files.get(filename)
        if raw is None:
            value = default
        else:
            try:
                value = json.loads(raw)
            except json.JSONDecodeError as exc:
                raise CorruptWorkspaceError(
                    f"{filename} is not valid JSON: {exc}.")
        if filename == "profile.json":
            if not isinstance(value, dict):
                raise CorruptWorkspaceError("profile.json must be an object.")
            profile = {"display_name": "", "home_currency": "USD",
                       "country": ""}
            profile.update({k: value[k] for k in profile if k in value})
            ws["profile"] = profile
        else:
            if not isinstance(value, list):
                raise CorruptWorkspaceError(f"{filename} must be a list.")
            ws[key] = value
    raw_tx = files.get("transactions.csv")
    if raw_tx is None:
        ws["transactions"] = []
    else:
        try:
            rows = list(csv.DictReader(io.StringIO(raw_tx)))
        except csv.Error as exc:
            raise CorruptWorkspaceError(
                f"transactions.csv parse error: {exc}.")
        txs = []
        for row in rows:
            if not row or not (row.get("id") or "").strip():
                continue
            record = {column: _unguard_cell(
                (row.get(column, "") or "")[:MAX_CELL_CHARS])
                for column in TX_CSV_COLUMNS}
            txs.append(record)
        ws["transactions"] = txs
    problems = validate_workspace(ws)
    if problems:
        raise CorruptWorkspaceError(
            "Workspace failed validation: " + "; ".join(problems[:5]))
    return ws


def load_workspace(workspace_dir: str) -> dict:
    """Load + validate a workspace directory (read-only)."""
    if not isinstance(workspace_dir, str) or not workspace_dir.strip():
        raise ValidationError("workspace_dir must be a non-empty path.")
    base = _confine(workspace_dir.strip(), ".")
    if not os.path.isdir(base):
        raise NotFoundError(f"No workspace directory at {base!r}.")
    files = {}
    for filename in WORKSPACE_FILES:
        path = _confine(base, filename)
        if os.path.isfile(path):
            files[filename] = _read_limited(path, name=filename)
    if "manifest.json" not in files:
        raise CorruptWorkspaceError(
            "manifest.json is missing: not a financial workspace.")
    return deserialize_workspace(files)


def _prune_backups(backup_root: str) -> None:
    try:
        entries = sorted(os.listdir(backup_root))
    except OSError:
        return
    for stale in entries[:-MAX_BACKUPS]:
        path = os.path.join(backup_root, stale)
        try:
            if os.path.isdir(path) and not os.path.islink(path):
                for name in os.listdir(path):
                    os.remove(os.path.join(path, name))
                os.rmdir(path)
        except OSError:
            continue


def save_workspace(ws: dict, workspace_dir: str,
                   expected_revision: int | None = None) -> dict:
    """Validate + atomically save. Stale revisions are refused, never merged.

    Keeps a backup of the previous revision (up to 5). Returns save metadata.
    """
    problems = validate_workspace(ws)
    if problems:
        raise ValidationError("; ".join(problems[:5]))
    if not isinstance(workspace_dir, str) or not workspace_dir.strip():
        raise ValidationError("workspace_dir must be a non-empty path.")
    base = _confine(workspace_dir.strip(), ".")
    os.makedirs(base, exist_ok=True)
    manifest_path = _confine(base, "manifest.json")
    current_revision = None
    if os.path.isfile(manifest_path):
        try:
            current = json.loads(_read_limited(manifest_path,
                                               name="manifest.json"))
            current_revision = current.get("revision")
        except CorruptWorkspaceError as exc:
            raise CorruptWorkspaceError(
                f"Refusing to overwrite an unreadable workspace: {exc.message}")
    if expected_revision is not None and current_revision is not None \
            and expected_revision != current_revision:
        raise StaleWorkspaceError(
            f"Workspace changed underneath you (expected revision "
            f"{expected_revision}, found {current_revision}). Reload and retry; "
            "nothing was saved.")
    if os.path.isfile(manifest_path):
        stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
        backup_dir = _confine(base, ".backups",
                              f"rev-{current_revision}-{stamp}")
        os.makedirs(backup_dir, exist_ok=True)
        for filename in WORKSPACE_FILES:
            src = _confine(base, filename)
            if os.path.isfile(src):
                with open(src, "rb") as handle:
                    data = handle.read()
                with open(_confine(backup_dir, filename), "wb") as handle:
                    handle.write(data)
        _prune_backups(_confine(base, ".backups"))
    files = serialize_workspace(ws)
    # Data files first, manifest last: a crash before the manifest write
    # leaves the previous consistent revision in place.
    ordered = [name for name in files if name != "manifest.json"]
    ordered.append("manifest.json")
    for filename in ordered:
        path = _confine(base, filename)
        tmp = path + f".tmp-{os.getpid()}"
        try:
            with open(tmp, "w", encoding="utf-8", newline="\n") as handle:
                handle.write(files[filename])
            os.replace(tmp, path)
        except OSError as exc:
            try:
                os.remove(tmp)
            except OSError:
                pass
            raise CorruptWorkspaceError(
                f"Interrupted while saving {filename}: {exc}. Reload and retry; "
                "the previous revision may still be intact.")
    os.makedirs(_confine(base, "reports"), exist_ok=True)
    return {"saved": True, "revision": ws["revision"],
            "updated_at": ws["updated_at"],
            "previous_revision": current_revision}


def save_report(ws: dict, workspace_dir: str, name: str,
                body: str) -> dict:
    """Save a generated report under reports/ (derived data, not ledger)."""
    if not _REPORT_NAME_RE.match(name or ""):
        raise ValidationError(
            "Report name must match [A-Za-z0-9][A-Za-z0-9_-]{0,63}.")
    if not isinstance(body, str) or len(body.encode("utf-8")) > MAX_FILE_BYTES:
        raise ValidationError("Report body is empty or exceeds 5 MiB.")
    base = _confine((workspace_dir or "").strip(), ".")
    reports = _confine(base, "reports")
    os.makedirs(reports, exist_ok=True)
    path = _confine(reports, name + ".md")
    tmp = path + f".tmp-{os.getpid()}"
    with open(tmp, "w", encoding="utf-8", newline="\n") as handle:
        handle.write(body)
    os.replace(tmp, path)
    return {"saved": True, "report": f"reports/{name}.md"}


def _resolve_workspace(params: dict) -> tuple:
    """Return (workspace, file_mode, workspace_dir). Exactly one source."""
    inline = params.get("workspace")
    directory = params.get("workspace_dir")
    if inline is not None and directory is not None:
        raise ValidationError(
            "Pass either workspace (inline) or workspace_dir, not both.")
    if directory is not None:
        return load_workspace(directory), True, directory
    if inline is None:
        raise ValidationError(
            "Pass workspace (inline JSON) or workspace_dir (saved files).")
    ws = deepcopy(_is_mapping(inline, name="workspace"))
    version = ws.get("schema_version", 0)
    if version != SCHEMA_VERSION:
        raise UnsupportedSchemaError(
            f"Inline workspace schema v{version}; engine reads "
            f"v{SCHEMA_VERSION} (use ledger_migrate first).")
    problems = validate_workspace(ws)
    if problems:
        raise ValidationError("; ".join(problems[:5]))
    return ws, False, ""


def _finish(ws: dict, file_mode: bool, directory: str, params: dict,
            summary: dict, assumptions: list, *, mutating: bool) -> tuple:
    if mutating:
        _touch(ws, str(params.get("command", "ledger")),
               summary.get("note", "ledger op"))
    home = ws.get("profile", {}).get("home_currency", "MULTI") or "MULTI"
    result = {"summary": summary, "revision": ws.get("revision", 0)}
    if file_mode:
        if mutating:
            expected = params.get("expected_revision")
            if expected is not None and (
                    isinstance(expected, bool)
                    or not isinstance(expected, int)):
                raise ValidationError("expected_revision must be an integer.")
            meta = save_workspace(ws, directory,
                                  expected_revision=expected)
            result["saved"] = meta
            result["persisted"] = True
        else:
            result["persisted"] = False
    else:
        result["persisted"] = False
        if mutating:
            result["workspace"] = ws
            assumptions = list(assumptions) + [
                "Inline mode: nothing was written to disk. Save the returned "
                "workspace yourself (file mode does this automatically)."]
    return home, result, assumptions


def execute(command: str, params: dict) -> tuple:
    """Run one ledger command. Returns (currency, result, assumptions)."""
    if command == "ledger_init":
        ws, summary, assumptions = init_workspace(params)
        home = ws["profile"]["home_currency"]
        result: dict[str, Any] = {"summary": summary, "revision": 0,
                                  "persisted": False}
        if params.get("workspace_dir"):
            meta = save_workspace(ws, params["workspace_dir"])
            result["saved"] = meta
            result["persisted"] = True
        else:
            result["workspace"] = ws
            assumptions = assumptions + [
                "Inline mode: save the returned workspace to keep it."]
        return home, result, assumptions
    if command == "ledger_migrate":
        ws, summary = migrate_bundle(params.get("bundle", {}))
        result = {"summary": summary, "revision": ws.get("revision", 0),
                  "persisted": False, "workspace": ws}
        assumptions = ["Migrated bundle returned inline; save it via file "
                       "mode or your own storage to keep it."]
        if params.get("workspace_dir"):
            meta = save_workspace(ws, params["workspace_dir"])
            result["saved"] = meta
            result["persisted"] = True
            del result["workspace"]
        return ws["profile"]["home_currency"], result, assumptions
    ws, file_mode, directory = _resolve_workspace(params)
    if command == "ledger_validate":
        problems = validate_workspace(ws)
        return ws["profile"]["home_currency"], {
            "summary": {"valid": not problems, "problems": problems},
            "revision": ws.get("revision", 0), "persisted": False}, []
    if command == "ledger_balances":
        home, result, assumptions = _finish(
            ws, file_mode, directory, params,
            {"note": "balances", **account_balances(ws)}, [], mutating=False)
        return home, result, assumptions
    if command == "ledger_reconcile":
        home, result, assumptions = _finish(
            ws, file_mode, directory, params,
            {"note": "reconcile",
             **reconcile(ws, params.get("snapshots"))}, [], mutating=False)
        return home, result, assumptions
    if command == "ledger_duplicates":
        home, result, assumptions = _finish(
            ws, file_mode, directory, params,
            {"note": "duplicates", **find_duplicates(ws)}, [], mutating=False)
        return home, result, assumptions
    if command == "ledger_report":
        report = monthly_report(ws, params.get("period", ""))
        summary: dict[str, Any] = {"note": "monthly report", **report}
        if params.get("save_as") and file_mode:
            lines = [f"# Monthly report {report['period']}", "",
                     f"Income: {report['income']}",
                     f"Expenses: {report['expenses']}",
                     f"Transfers: {report['transfers']}",
                     f"Savings rate: {report['savings_rate']}"]
            summary["report_file"] = save_report(
                ws, directory, params["save_as"], "\n".join(lines) + "\n")
        home, result, assumptions = _finish(
            ws, file_mode, directory, params, summary, [], mutating=False)
        return home, result, assumptions
    if command == "ledger_export":
        bundle = export_bundle(ws)
        summary = {"note": "export", "format": params.get("format", "bundle")}
        if params.get("format") == "csv":
            summary["csv_text"] = export_ledger_csv(ws)
        else:
            summary["bundle"] = bundle
        home, result, assumptions = _finish(
            ws, file_mode, directory, params, summary,
            ["Export is a snapshot; the ledger keeps living separately."],
            mutating=False)
        return home, result, assumptions
    if command == "ledger_add_account":
        record = _add_account(ws, params)
        return _finish(ws, file_mode, directory, params,
                       {"note": f"account {record['name']}",
                        "account": record}, [], mutating=True)
    if command == "ledger_add_category":
        record = _add_category(ws, params)
        return _finish(ws, file_mode, directory, params,
                       {"note": f"category {record['name']}",
                        "category": record}, [], mutating=True)
    if command in ("ledger_add_income", "ledger_add_expense",
                   "ledger_add_transfer"):
        op = {"ledger_add_income": add_income,
              "ledger_add_expense": add_expense,
              "ledger_add_transfer": add_transfer}[command]
        record, duplicate = op(params, ws)
        note = ("replayed existing transaction (idempotent)"
                if duplicate else f"added {record['type']} {record['id']}")
        return _finish(ws, file_mode, directory, params,
                       {"note": note, "transaction": record,
                        "duplicate": duplicate}, [], mutating=True)
    if command == "ledger_update":
        record = update_transaction(params, ws)
        return _finish(ws, file_mode, directory, params,
                       {"note": f"updated {record['id']}",
                        "transaction": record}, [], mutating=True)
    if command == "ledger_delete":
        record = delete_transaction(params, ws)
        return _finish(ws, file_mode, directory, params,
                       {"note": f"deleted {record['id']}",
                        "deleted": record},
                       ["Deletion is permanent; file mode kept a backup."],
                       mutating=True)
    if command == "ledger_budget":
        record, duplicate = create_budget(params, ws)
        return _finish(ws, file_mode, directory, params,
                       {"note": "budget saved", "budget": record,
                        "duplicate": duplicate}, [], mutating=True)
    if command == "ledger_debt_payment":
        record, payment, duplicate = record_debt_payment(params, ws)
        return _finish(ws, file_mode, directory, params,
                       {"note": "debt payment recorded",
                        "transaction": record, "payment": payment,
                        "duplicate": duplicate},
                       ["One expense leg + one payment log describe the same "
                        "money; never add them together."], mutating=True)
    if command == "ledger_goal":
        goal, created = update_goal(params, ws)
        return _finish(ws, file_mode, directory, params,
                       {"note": "goal created" if created else "goal updated",
                        "goal": goal},
                       ["Goals track targets; move money with transfers."],
                       mutating=True)
    if command == "ledger_import":
        items, summary = import_csv_table(params, ws)
        summary = {"note": "csv staged for review", **summary}
        if not params.get("include_items"):
            summary["items_truncated"] = len(items)
        else:
            summary["items"] = items
        return _finish(ws, file_mode, directory, params, summary,
                       ["Nothing committed: review then ledger_commit."],
                       mutating=True)
    if command == "ledger_commit":
        committed, summary = commit_import(params, ws)
        return _finish(ws, file_mode, directory, params,
                       {"note": "import committed", **summary,
                        "committed": committed}, [], mutating=True)
    raise ValidationError(f"Unknown ledger command {command!r}.")


LEDGER_COMMANDS = {
    "ledger_init": "Create a new financial workspace.",
    "ledger_validate": "Validate a workspace; list problems.",
    "ledger_balances": "Per-account computed balances.",
    "ledger_reconcile": "Compare computed vs statement balances.",
    "ledger_duplicates": "Find potential duplicate transactions.",
    "ledger_report": "Monthly income/spending/budget report.",
    "ledger_export": "Export a portable bundle or CSV snapshot.",
    "ledger_add_account": "Add an account.",
    "ledger_add_category": "Add a category.",
    "ledger_add_income": "Record income (idempotent).",
    "ledger_add_expense": "Record an expense (idempotent).",
    "ledger_add_transfer": "Record a transfer (idempotent).",
    "ledger_update": "Update a transaction.",
    "ledger_delete": "Delete a transaction (needs confirm:true).",
    "ledger_budget": "Create a budget.",
    "ledger_debt_payment": "Record a debt payment + linked expense.",
    "ledger_goal": "Create or update a savings goal.",
    "ledger_import": "Stage a CSV import for review (no commit).",
    "ledger_commit": "Commit approved import-review items.",
    "ledger_migrate": "Migrate a v0/bare bundle to schema v1.",
}
