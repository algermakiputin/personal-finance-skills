"""Financial data providers: one common record shape, many sources.

Providers implemented or specified:

* ``conversation`` — facts the user states in chat (stateless mode).
* ``local_file`` — the portable ``my-finances/`` workspace (ledger.py).
* ``spreadsheet`` — CSV/table snapshots (specified; reuse ledger import).
* ``huntervault_mcp`` — the Hunter Vault MCP server's tool outputs,
  normalized here. The host AI platform owns the authorized MCP
  connection; these scripts never open network connections themselves.
  They only parse tool result text the host already retrieved.

Hunter Vault parsing is pinned to ``hunter-vault-mcp`` 0.1.0 line
formats. Anything that does not parse is reported under ``unparsed`` —
never dropped, never guessed.

Standard library only. No network access.
"""

from __future__ import annotations

import re
from datetime import datetime, timezone
from typing import Any

from .money import FinanceError, ValidationError, parse_amount, quantize, to_str

_CURRENCY_RE = re.compile(r"^[A-Za-z]{3}$")
_DATE_RE = re.compile(r"^(\d{4})-(\d{2})-(\d{2})$")


def _check_currency(value: Any, *, name: str = "currency") -> str:
    if not isinstance(value, str) or not _CURRENCY_RE.match(value.strip()):
        raise ValidationError(
            f"{name} must be a 3-letter ISO code such as USD, got {value!r}.")
    return value.strip().upper()


def _check_date(value: Any, *, name: str = "date") -> str:
    from datetime import date as _date

    if not isinstance(value, str):
        raise ValidationError(f"{name} must be a YYYY-MM-DD string.")
    match = _DATE_RE.match(value.strip())
    if not match:
        raise ValidationError(f"{name} must be YYYY-MM-DD, got {value!r}.")
    year, month, day = (int(part) for part in match.groups())
    try:
        _date(year, month, day)
    except ValueError:
        raise ValidationError(f"{name} is not a real date: {value!r}.")
    return value.strip()

__all__ = [
    "COMMON_SCHEMA_VERSION",
    "MCP_SERVER_PIN",
    "MCP_READ_TOOLS",
    "MCP_WRITE_TOOLS",
    "PROVIDER_COMMANDS",
    "normalize_conversation_records",
    "normalize_mcp_tool",
    "scope_gate",
    "freshness_notes",
    "execute_provider",
]

COMMON_SCHEMA_VERSION = 1
MCP_SERVER_PIN = "0.1.0"

MCP_READ_TOOLS = (
    "get_account_summary",
    "get_net_worth",
    "get_spending_summary",
    "get_budget_progress",
    "get_debt_summary",
    "get_goal_progress",
    "get_upcoming_bills",
)
MCP_WRITE_TOOLS = ("log_expense", "log_income")

_AMOUNT = r"[\d,]+\.\d{2}"
_CCY = r"[A-Z]{3}"

_RE_ACCOUNT = re.compile(rf"^- (.+) \((.+)\): ({_CCY}) ({_AMOUNT})$")
_RE_NET_ITEM = re.compile(rf"({_CCY}) ({_AMOUNT})")
_RE_SPENDING = re.compile(rf"^- (.+): ({_CCY}) ({_AMOUNT}) \((\d+) expenses?\)$")
_RE_BUDGET_SET = re.compile(rf"^- (.+): ({_AMOUNT}) of ({_AMOUNT})( — OVER BUDGET)?$")
_RE_BUDGET_UNSET = re.compile(rf"^- (.+): ({_AMOUNT}) spent \(no budget set\)$")
_RE_DEBT = re.compile(
    rf"^- (.+): ({_CCY}) ({_AMOUNT}) owed \(min ({_AMOUNT}), ([\d.]+)% APR\)$")
_RE_GOAL = re.compile(rf"^- (.+): ({_CCY}) ({_AMOUNT}) of ({_AMOUNT}) \((\d+)%\)$")
_RE_BILL_PAID = re.compile(rf"^- (.+): ({_CCY}) ({_AMOUNT}) — paid for (\d{{4}}-\d{{2}})$")
_RE_BILL_DUE = re.compile(rf"^- (.+): ({_CCY}) ({_AMOUNT}) — due in (\d+) days?$")
_RE_TRUNCATED = re.compile(r"^…and (\d+) more$")
_RE_LOGGED = re.compile(
    rf"^Logged ({_CCY}) ({_AMOUNT}) .*\(entry key ([0-9a-f-]{{36}}).*\).*$")


def _utcnow() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def _clean_amount(raw: str) -> str:
    return to_str(quantize(parse_amount(raw.replace(",", ""),
                                       name="mcp amount")))


def _envelope(tool: str, retrieved_at: str | None) -> dict:
    return {"tool": tool, "server_version_pinned": MCP_SERVER_PIN,
            "retrieved_at": retrieved_at or _utcnow(),
            "records": [], "unparsed": [], "warnings": []}


def _note_truncation(line: str, envelope: dict) -> bool:
    match = _RE_TRUNCATED.match(line.strip())
    if match:
        envelope["warnings"].append(
            f"Tool output truncated by the server ({match.group(1)} more "
            "rows hidden); totals may understate.")
        envelope["truncated"] = True
        return True
    return False


def _skip_line(line: str) -> bool:
    text = line.strip()
    return not text or text.startswith("Total") or text.startswith("Spending for") \
        or text.startswith("Budget progress for")


def normalize_conversation_records(params: dict) -> tuple:
    """Validate user-stated facts into common-shape records (stateless).

    Accepts {accounts?, debts?, transactions?} with plain fields and
    returns normalized records plus the assumptions a reviewer needs.
    Unknown fields are rejected so typos cannot silently vanish.
    """
    if not isinstance(params, dict):
        raise ValidationError("params must be an object.")
    records: dict[str, list] = {"accounts": [], "debts": [],
                                "transactions": []}
    assumptions = ["User-stated figures; nothing independently verified."]
    for pos, account in enumerate(params.get("accounts", []) or []):
        if not isinstance(account, dict):
            raise ValidationError(f"accounts[{pos}] must be an object.")
        unknown = set(account) - {"name", "type", "currency", "balance"}
        if unknown:
            raise ValidationError(f"accounts[{pos}] unknown fields: {unknown}.")
        name = account.get("name", "")
        if not isinstance(name, str) or not name.strip():
            raise ValidationError(f"accounts[{pos}].name is required.")
        records["accounts"].append({
            "name": name.strip(), "type": account.get("type", "account"),
            "currency": _check_currency(account.get("currency")),
            "balance": to_str(quantize(parse_amount(
                account.get("balance", "0"), name="balance",
                allow_negative=True)))})
    for pos, debt in enumerate(params.get("debts", []) or []):
        if not isinstance(debt, dict):
            raise ValidationError(f"debts[{pos}] must be an object.")
        unknown = set(debt) - {"name", "currency", "balance", "apr",
                               "minimum_payment"}
        if unknown:
            raise ValidationError(f"debts[{pos}] unknown fields: {unknown}.")
        name = debt.get("name", "")
        if not isinstance(name, str) or not name.strip():
            raise ValidationError(f"debts[{pos}].name is required.")
        entry: dict[str, Any] = {
            "name": name.strip(),
            "currency": _check_currency(debt.get("currency")),
            "balance": to_str(quantize(parse_amount(
                debt.get("balance", "0"), name="balance")))}
        if debt.get("apr") is None:
            entry["apr"] = None
            assumptions.append(
                f"Debt {name!r}: APR not stated; never treat as zero.")
        else:
            entry["apr"] = to_str(parse_amount(debt.get("apr"), name="apr"))
        if debt.get("minimum_payment") is not None:
            entry["minimum_payment"] = to_str(quantize(parse_amount(
                debt.get("minimum_payment"), name="minimum_payment")))
        records["debts"].append(entry)
    for pos, tx in enumerate(params.get("transactions", []) or []):
        if not isinstance(tx, dict):
            raise ValidationError(f"transactions[{pos}] must be an object.")
        unknown = set(tx) - {"type", "date", "description", "amount",
                             "currency", "account"}
        if unknown:
            raise ValidationError(
                f"transactions[{pos}] unknown fields: {unknown}.")
        ttype = tx.get("type", "expense")
        if ttype not in ("income", "expense"):
            raise ValidationError(
                f"transactions[{pos}].type must be income or expense.")
        records["transactions"].append({
            "type": ttype, "date": _check_date(tx.get("date")),
            "description": str(tx.get("description", "")).strip(),
            "amount": to_str(quantize(parse_amount(tx.get("amount"),
                                                  name="amount"))),
            "currency": _check_currency(tx.get("currency")),
            "account": str(tx.get("account", "")).strip()})
    return records, assumptions


def _parse_account_summary(text: str, envelope: dict) -> None:
    if "No synced accounts found" in text:
        envelope["warnings"].append("No synced accounts (cloud sync off?).")
        return
    for line in text.splitlines():
        if _skip_line(line) or _note_truncation(line, envelope):
            continue
        match = _RE_ACCOUNT.match(line.strip())
        if not match:
            envelope["unparsed"].append({"line": line[:200],
                                         "reason": "not an account row"})
            continue
        name, atype, code, amount = match.groups()
        envelope["records"].append(
            {"kind": "account", "name": name, "type": atype,
             "currency": code, "balance": _clean_amount(amount)})


def _parse_net_worth(text: str, envelope: dict) -> None:
    if "No synced accounts or debts found" in text:
        envelope["warnings"].append("No synced accounts or debts.")
        return
    for line in text.splitlines():
        if line.strip().startswith("Net worth:"):
            for code, amount in _RE_NET_ITEM.findall(line):
                envelope["records"].append(
                    {"kind": "net_worth", "currency": code,
                     "total": _clean_amount(amount)})


def _parse_spending_summary(text: str, envelope: dict) -> None:
    if "No spending recorded for" in text:
        envelope["warnings"].append(text.strip()[:200])
        return
    for line in text.splitlines():
        if _skip_line(line) or _note_truncation(line, envelope):
            continue
        match = _RE_SPENDING.match(line.strip())
        if not match:
            envelope["unparsed"].append({"line": line[:200],
                                         "reason": "not a spending row"})
            continue
        name, code, amount, count = match.groups()
        envelope["records"].append(
            {"kind": "spending", "category": name, "currency": code,
             "total": _clean_amount(amount), "count": int(count)})


def _parse_budget_progress(text: str, envelope: dict) -> None:
    if "No synced budget categories found" in text:
        envelope["warnings"].append("No synced budget categories.")
        return
    envelope["warnings"].append(
        "Budget rows carry no currency codes; confirm the currency with "
        "the user before doing math.")
    for line in text.splitlines():
        if _skip_line(line) or _note_truncation(line, envelope):
            continue
        stripped = line.strip()
        match = _RE_BUDGET_SET.match(stripped)
        if match:
            name, used, planned, over = match.groups()
            envelope["records"].append(
                {"kind": "budget", "category": name, "currency": None,
                 "used": _clean_amount(used),
                 "planned": _clean_amount(planned),
                 "over_budget": bool(over)})
            continue
        match = _RE_BUDGET_UNSET.match(stripped)
        if match:
            name, used = match.groups()
            envelope["records"].append(
                {"kind": "budget", "category": name, "currency": None,
                 "used": _clean_amount(used), "planned": None,
                 "over_budget": False})
            continue
        envelope["unparsed"].append({"line": line[:200],
                                     "reason": "not a budget row"})


def _parse_debt_summary(text: str, envelope: dict) -> None:
    if "No synced debts found" in text:
        envelope["warnings"].append("No synced debts (or sync off).")
        return
    for line in text.splitlines():
        if _skip_line(line) or _note_truncation(line, envelope):
            continue
        match = _RE_DEBT.match(line.strip())
        if not match:
            envelope["unparsed"].append({"line": line[:200],
                                         "reason": "not a debt row"})
            continue
        name, code, balance, minimum, apr = match.groups()
        envelope["records"].append(
            {"kind": "debt", "name": name, "currency": code,
             "balance": _clean_amount(balance),
             "minimum_payment": _clean_amount(minimum),
             "apr_percent": apr})


def _parse_goal_progress(text: str, envelope: dict) -> None:
    if "No synced goals found" in text:
        envelope["warnings"].append("No synced goals.")
        return
    for line in text.splitlines():
        if _skip_line(line) or _note_truncation(line, envelope):
            continue
        match = _RE_GOAL.match(line.strip())
        if not match:
            envelope["unparsed"].append({"line": line[:200],
                                         "reason": "not a goal row"})
            continue
        name, code, current, target, pct = match.groups()
        envelope["records"].append(
            {"kind": "goal", "name": name, "currency": code,
             "current": _clean_amount(current),
             "target": _clean_amount(target), "percent": int(pct)})


def _parse_upcoming_bills(text: str, envelope: dict) -> None:
    if "No active synced bills found" in text:
        envelope["warnings"].append("No active synced bills.")
        return
    for line in text.splitlines():
        stripped = line.strip()
        if _skip_line(line) or _note_truncation(line, envelope):
            continue
        match = _RE_BILL_PAID.match(stripped)
        if match:
            name, code, amount, period = match.groups()
            envelope["records"].append(
                {"kind": "bill", "name": name, "currency": code,
                 "amount": _clean_amount(amount), "paid": True,
                 "period": period})
            continue
        match = _RE_BILL_DUE.match(stripped)
        if match:
            name, code, amount, days = match.groups()
            envelope["records"].append(
                {"kind": "bill", "name": name, "currency": code,
                 "amount": _clean_amount(amount), "paid": False,
                 "due_in_days": int(days)})
            continue
        envelope["unparsed"].append({"line": line[:200],
                                     "reason": "not a bill row"})


def _parse_logged(text: str, envelope: dict, kind: str) -> None:
    match = _RE_LOGGED.match(text.strip())
    if not match:
        envelope["unparsed"].append(
            {"line": text.strip()[:200],
             "reason": "not a log confirmation line"})
        return
    code, amount, key = match.groups()
    envelope["records"].append(
        {"kind": kind, "currency": code, "amount": _clean_amount(amount),
         "entry_key": key})


_MCP_PARSERS = {
    "get_account_summary": _parse_account_summary,
    "get_net_worth": _parse_net_worth,
    "get_spending_summary": _parse_spending_summary,
    "get_budget_progress": _parse_budget_progress,
    "get_debt_summary": _parse_debt_summary,
    "get_goal_progress": _parse_goal_progress,
    "get_upcoming_bills": _parse_upcoming_bills,
    "log_expense": lambda text, env: _parse_logged(text, env, "logged_expense"),
    "log_income": lambda text, env: _parse_logged(text, env, "logged_income"),
}


def normalize_mcp_tool(tool: str, text: str,
                       retrieved_at: str | None = None) -> dict:
    """Parse one MCP tool result into common-shape records.

    Unknown tools are rejected; unparseable lines are kept under
    ``unparsed`` with reasons. Callers must surface ``warnings`` and
    ``unparsed`` to the user instead of presenting partial data as fact.
    """
    if tool not in _MCP_PARSERS:
        raise ValidationError(
            f"Unknown MCP tool {tool!r}; expected one of "
            f"{sorted(_MCP_PARSERS)} (server {MCP_SERVER_PIN}).")
    if not isinstance(text, str) or not text.strip():
        raise ValidationError("MCP tool text must be a non-empty string.")
    envelope = _envelope(tool, retrieved_at)
    _MCP_PARSERS[tool](text, envelope)
    if envelope["unparsed"]:
        envelope["warnings"].append(
            f"{len(envelope['unparsed'])} line(s) did not match the "
            f"server-{MCP_SERVER_PIN} format; shown as unparsed, not used.")
    return envelope


def scope_gate(granted: str, operation: str) -> dict:
    """Pure scope check mirroring the MCP server's read/write split.

    ``granted`` is the space-separated scope string (e.g. "read" or
    "read write"). ``operation`` is read_* / write_* style; anything not
    starting with "read" needs the write scope.
    """
    if not isinstance(granted, str):
        raise ValidationError("granted scopes must be a string.")
    if not isinstance(operation, str) or not operation.strip():
        raise ValidationError("operation must be a non-empty string.")
    have = set(granted.split())
    need = "read" if operation.strip().startswith("read") else "write"
    allowed = need in have
    return {"allowed": allowed, "need": need,
            "have": sorted(have), "operation": operation.strip(),
            "reason": ("ok" if allowed else
                       f"operation needs the {need!r} scope; granted: "
                       f"{sorted(have) or 'none'}. Reconnect with {need} "
                       "access or stay in a read-only workflow.")}


def freshness_notes(params: dict) -> dict:
    """Turn sync metadata the host supplies into report warnings.

    The scripts cannot observe sync state themselves; the host passes
    what the app shows (last_sync_at, pending_changes?, cloud_sync_on?).
    Missing metadata produces an explicit unknown-freshness warning —
    never an assumption of freshness.
    """
    if not isinstance(params, dict):
        raise ValidationError("params must be an object.")
    warnings = []
    if params.get("cloud_sync_on") is False:
        warnings.append("Cloud sync is OFF: connected tools see no device "
                        "data. Turn sync on or work from files.")
        return {"fresh": False, "warnings": warnings}
    last = params.get("last_sync_at")
    if not last:
        warnings.append("Sync time unknown: treat connected figures as "
                        "possibly stale until the app confirms a sync.")
        return {"fresh": False, "warnings": warnings}
    try:
        synced = datetime.fromisoformat(str(last).replace("Z", "+00:00"))
    except ValueError:
        raise ValidationError("last_sync_at must be ISO-8601.")
    now = datetime.now(timezone.utc)
    age_hours = (now - synced).total_seconds() / 3600
    if age_hours < 0:
        warnings.append("last_sync_at is in the future; check the clock.")
        return {"fresh": False, "warnings": warnings}
    if age_hours > 72:
        warnings.append(f"Last sync {age_hours / 24:.1f} days ago: figures "
                        "are likely stale; sync the app first.")
        return {"fresh": False, "warnings": warnings}
    if params.get("pending_changes"):
        warnings.append("The app reports unsynced changes: connected "
                        "figures may lag the device.")
        return {"fresh": False, "warnings": warnings}
    return {"fresh": True, "warnings": [
        f"Last sync {age_hours:.1f}h ago; figures reflect synced data only."]}


def execute_provider(command: str, params: dict) -> tuple:
    """Run one provider command. Returns (currency, result, assumptions)."""
    if command == "mcp_normalize":
        envelope = normalize_mcp_tool(params.get("tool", ""),
                                      params.get("text", ""),
                                      params.get("retrieved_at"))
        return "MULTI", {"summary": {
            "note": f"normalized {envelope['tool']}",
            **envelope}}, ["MCP text parsed against the pinned server "
                           f"{MCP_SERVER_PIN} formats; unparsed lines are "
                           "reported, never used."]
    if command == "mcp_conversation":
        records, assumptions = normalize_conversation_records(params)
        return "MULTI", {"summary": {"note": "conversation normalized",
                                     "records": records}}, assumptions
    if command == "mcp_scope":
        verdict = scope_gate(params.get("granted", ""),
                             params.get("operation", ""))
        return "MULTI", {"summary": {"note": "scope check",
                                     **verdict}}, []
    if command == "mcp_freshness":
        verdict = freshness_notes(params)
        return "MULTI", {"summary": {"note": "freshness check",
                                     **verdict}}, []
    raise ValidationError(f"Unknown provider command {command!r}.")


PROVIDER_COMMANDS = {
    "mcp_normalize": "Parse an MCP tool result into records.",
    "mcp_conversation": "Validate user-stated facts into records.",
    "mcp_scope": "Check read/write scope for an operation.",
    "mcp_freshness": "Turn sync metadata into freshness warnings.",
}
