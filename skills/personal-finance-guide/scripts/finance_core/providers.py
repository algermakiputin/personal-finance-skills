"""Financial data providers: one common record shape, many sources.

Providers implemented or specified:

* ``conversation`` — facts the user states in chat (stateless mode).
* ``local_file`` — the portable ``my-finances/`` workspace (ledger.py).
* ``spreadsheet`` — offline CSV/table snapshots (Sheets/Excel exports),
  normalized here; live sheets stay host-mediated (see
  docs/connected-finance-architecture.md).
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

import csv
import io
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
    "SPREADSHEET_PROFILES",
    "COLUMN_ALIASES",
    "normalize_conversation_records",
    "normalize_mcp_tool",
    "scope_gate",
    "freshness_notes",
    "normalize_spreadsheet_table",
    "normalize_spreadsheet_bundle",
    "emit_spreadsheet_csv",
    "sniff_delimiter",
    "spreadsheet_profiles",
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


SPREADSHEET_MAX_BYTES = 5 * 1024 * 1024
SPREADSHEET_MAX_ROWS = 20000
SPREADSHEET_DELIMITERS = (",", ";", "\t", "|")

COLUMN_ALIASES = {
    "date": ("date", "posted", "transaction date", "value date",
             "booking date", "posting date"),
    "description": ("description", "details", "memo", "narrative", "payee",
                    "merchant", "name"),
    "amount": ("amount", "value", "total", "sum", "net"),
    "debit": ("debit", "out", "withdrawal", "paid out", "money out",
              "debits"),
    "credit": ("credit", "in", "deposit", "paid in", "money in",
               "credits"),
    "currency": ("currency", "ccy", "curr", "cur"),
    "type": ("type", "kind", "transaction type", "direction"),
    "account": ("account", "account name"),
}

SPREADSHEET_PROFILES = {
    "google_sheets": {
        "delimiter": ",",
        "date_preference": ("ISO", "MDY", "DMY"),
        "notes": "Google Sheets CSV export: comma-delimited, UTF-8, "
                 "ISO-like dates in most locales.",
    },
    "excel": {
        "delimiter": "auto",
        "date_preference": ("MDY", "DMY", "ISO"),
        "notes": "Excel CSV export: comma (US) or semicolon (EU locales); "
                 "may carry a UTF-8 BOM, which is stripped.",
    },
    "generic": {
        "delimiter": "auto",
        "date_preference": ("ISO", "MDY", "DMY"),
        "notes": "Any CSV: delimiter and header are sniffed.",
    },
}

_ALIAS_VOCAB = {alias for aliases in COLUMN_ALIASES.values()
                for alias in aliases}

_AMOUNT_LIKE_RE = re.compile(r"^-?\d[\d, ]*(\.\d{1,4})?$")
_DATE_LIKE_RE = re.compile(r"^(\d{4}-\d{1,2}-\d{1,2}"
                           r"|\d{1,2}[/.\-]\d{1,2}[/.\-]\d{2,4})$")


def spreadsheet_profiles() -> dict:
    """Describe the available spreadsheet mapping profiles."""
    return {"profiles": [
        {"name": name, "delimiter": spec["delimiter"],
         "date_preference": list(spec["date_preference"]),
         "notes": spec["notes"]}
        for name, spec in SPREADSHEET_PROFILES.items()
    ]}


def sniff_delimiter(text: str, sample_lines: int = 5) -> tuple:
    """Sniff , ; tab or | from the first non-empty lines.

    Returns (delimiter, confident). A delimiter wins when it appears in
    every sampled line with identical counts; ties break toward the
    listed order. Falls back to comma without confidence.
    """
    lines = [line for line in text.splitlines()
             if line.strip()][:max(sample_lines, 1)]
    if not lines:
        raise ValidationError("csv_text has no content to sniff.")
    best = ","
    best_total = -1
    confident = False
    for candidate in SPREADSHEET_DELIMITERS:
        counts = [line.count(candidate) for line in lines]
        if min(counts) > 0 and len(set(counts)) == 1:
            total = sum(counts)
            if total > best_total:
                best, best_total, confident = candidate, total, True
    return best, confident


def _looks_like_amount(cell: str) -> bool:
    text = cell.strip().replace("\u00a0", "")
    return bool(text) and bool(_AMOUNT_LIKE_RE.match(text))


def _looks_like_date(cell: str) -> bool:
    return bool(_DATE_LIKE_RE.match(cell.strip()))


def _detect_header(rows: list) -> bool:
    """Decide whether the first row is a header row.

    True when any first-row cell matches a known column alias, or when
    the first row holds no amount/date-like cell while a later sampled
    row does. Deterministic; override with header=true/false.
    """
    first = rows[0]
    lowered = {str(cell).strip().lower() for cell in first}
    if lowered & _ALIAS_VOCAB:
        return True

    def _has_value(row):
        return any(_looks_like_amount(str(cell))
                   or _looks_like_date(str(cell)) for cell in row)

    if not _has_value(first) and any(_has_value(row) for row in rows[1:4]):
        return True
    return False


def _spreadsheet_guard(text: str) -> str:
    if text and (text[0] in "=+-@\t\r\n" or text[0] in "＝＋－＠"):
        return "'" + text
    return text


def _spreadsheet_unguard(text: str) -> str:
    if (len(text) >= 2 and text[0] == "'"
            and (text[1] in "=+-@\t\r\n" or text[1] in "＝＋－＠")):
        return text[1:]
    return text


def _spreadsheet_date(raw: str, preference: tuple, *, row_no: int) -> str | None:
    from datetime import date as _date

    text = raw.strip()
    if not text:
        return None
    iso = re.fullmatch(r"(\d{4})-(\d{1,2})-(\d{1,2})", text)
    if iso and "ISO" in preference:
        try:
            return _date(int(iso.group(1)), int(iso.group(2)),
                         int(iso.group(3))).isoformat()
        except ValueError:
            return None
    parts = re.split(r"[/.\-]", text)
    if len(parts) == 3:
        try:
            first, second, year = (int(part) for part in parts)
        except ValueError:
            return None
        if year < 100:
            year += 2000
        for style in preference:
            if style == "ISO":
                continue
            month, day = (first, second) if style == "MDY" else (second, first)
            try:
                return _date(year, month, day).isoformat()
            except ValueError:
                continue
    return None


def _spreadsheet_amount(raw: str, *, row_no: int, name: str,
                        decimal_comma: bool = False) -> str | None:
    text = "".join(raw.split())
    if decimal_comma and "," in text:
        # EU layout (1.234,56): dots group thousands, comma is decimal.
        text = text.replace(".", "").replace(",", ".")
    else:
        text = text.replace(",", "")
    if not text:
        return None
    try:
        return to_str(quantize(parse_amount(text, name=name,
                                            allow_negative=True)))
    except ValidationError:
        return None


def normalize_spreadsheet_table(params: dict) -> tuple:
    """Normalize one CSV export into a canonical table (offline).

    Params: {csv_text, name?, profile? (google_sheets|excel|generic),
    delimiter? ("auto" or one of , ; tab |), header? ("auto"|bool),
    mapping? ({canonical: column}), defaults? ({currency?, type?,
    account?, date_format?})}. Returns (table, assumptions).
    """
    if not isinstance(params, dict):
        raise ValidationError("params must be an object.")
    raw_text = params.get("csv_text")
    if not isinstance(raw_text, str) or not raw_text.strip():
        raise ValidationError("csv_text must be a non-empty string.")
    text = raw_text.lstrip("\ufeff")
    if len(text.encode("utf-8")) > SPREADSHEET_MAX_BYTES:
        raise ValidationError(
            "csv_text exceeds the %d byte limit." % SPREADSHEET_MAX_BYTES)
    name = params.get("name", "sheet")
    if not isinstance(name, str) or not name.strip():
        raise ValidationError("name must be a non-empty string.")
    profile_name = params.get("profile", "generic")
    if profile_name not in SPREADSHEET_PROFILES:
        raise ValidationError(
            f"Unknown spreadsheet profile {profile_name!r}; expected one of "
            f"{sorted(SPREADSHEET_PROFILES)}.")
    profile = SPREADSHEET_PROFILES[profile_name]
    requested = params.get("delimiter", "auto")
    if requested == "auto":
        sniffed, confident = sniff_delimiter(text)
        delimiter = sniffed if profile["delimiter"] == "auto" \
            else profile["delimiter"]
        if profile["delimiter"] != "auto" and sniffed != delimiter:
            confident = False
    elif requested in SPREADSHEET_DELIMITERS:
        delimiter, confident = requested, True
    else:
        raise ValidationError(
            "delimiter must be 'auto' or one of comma, semicolon, tab, pipe.")
    try:
        parsed = list(csv.reader(io.StringIO(text), delimiter=delimiter))
    except csv.Error as exc:
        raise ValidationError(f"CSV parse error: {exc}.")
    rows = [row for row in parsed if any(str(cell).strip() for cell in row)]
    if not rows:
        raise ValidationError("CSV has no data rows.")
    header_opt = params.get("header", "auto")
    if header_opt == "auto":
        has_header = _detect_header(rows)
        header_note = "sniffed"
    elif header_opt is True:
        has_header, header_note = True, "explicit"
    elif header_opt is False:
        has_header, header_note = False, "explicit"
    else:
        raise ValidationError("header must be 'auto', true, or false.")
    if has_header:
        columns = [str(cell).strip() for cell in rows[0]]
        data = rows[1:]
        first_no = 2
    else:
        width = max(len(row) for row in rows)
        columns = ["column_%d" % n for n in range(1, width + 1)]
        data = rows
        first_no = 1
    lowered = [col.lower() for col in columns]
    if len(set(lowered)) != len(columns):
        dupes = sorted({col for col in columns if lowered.count(col.lower()) > 1})
        raise ValidationError(f"Duplicate column names: {dupes}.")
    if len(data) > SPREADSHEET_MAX_ROWS:
        raise ValidationError(
            f"CSV has {len(data)} rows; the limit is {SPREADSHEET_MAX_ROWS}.")
    mapping_in = params.get("mapping", {})
    if not isinstance(mapping_in, dict):
        raise ValidationError("mapping must be an object.")
    unknown = sorted(set(mapping_in) - set(COLUMN_ALIASES))
    if unknown:
        raise ValidationError(f"Unknown mapping keys: {unknown}.")
    for key, column in mapping_in.items():
        if column not in columns:
            raise ValidationError(
                f"mapping[{key}] column {column!r} is not in the header.")
    mapped: dict = dict(mapping_in)
    if not has_header and not mapped:
        raise ValidationError(
            "Headerless CSVs need an explicit mapping of canonical fields "
            "to column_1..N names.")
    for column in columns:
        if column in mapped.values():
            continue
        alias = column.strip().lower()
        for canonical, aliases in COLUMN_ALIASES.items():
            if canonical not in mapped and alias in aliases:
                mapped[canonical] = column
                break
    unmapped = [col for col in columns if col not in mapped.values()]
    defaults = params.get("defaults", {})
    if not isinstance(defaults, dict):
        raise ValidationError("defaults must be an object.")
    default_currency = defaults.get("currency")
    if default_currency is not None:
        default_currency = _check_currency(default_currency,
                                           name="defaults.currency")
    default_type = defaults.get("type", "")
    if default_type and default_type not in ("income", "expense", "transfer"):
        raise ValidationError("defaults.type must be income/expense/transfer.")
    default_account = str(defaults.get("account", "") or "")
    date_format = defaults.get("date_format", None)
    if date_format is None:
        preference = tuple(profile["date_preference"])
    elif isinstance(date_format, str):
        preference = (date_format,)
    elif isinstance(date_format, list):
        preference = tuple(date_format)
    else:
        raise ValidationError("defaults.date_format must be a string or list.")
    for style in preference:
        if style not in ("ISO", "MDY", "DMY"):
            raise ValidationError(
                f"date_format style {style!r} unknown; use ISO/MDY/DMY.")
    out_rows = []
    for offset, row in enumerate(data):
        row_no = first_no + offset
        padded = list(row) + [""] * (len(columns) - len(row))
        issues = []
        if len(row) > len(columns):
            issues.append("row has %d extra cell(s) beyond the header; "
                          "dropped" % (len(row) - len(columns)))
        cells = {column: _spreadsheet_unguard(str(padded[pos]).strip())
                 for pos, column in enumerate(columns)}
        mapped_cells: dict = {}
        for canonical, column in sorted(mapped.items()):
            value = cells[column]
            if canonical == "date":
                iso = _spreadsheet_date(value, preference, row_no=row_no)
                mapped_cells["date"] = value
                mapped_cells["date_iso"] = iso
                if value and iso is None:
                    issues.append(f"date {value!r} is not parseable")
            elif canonical in ("amount", "debit", "credit"):
                normalized = _spreadsheet_amount(
                    value, row_no=row_no, name=canonical,
                    decimal_comma=(delimiter == ";")) if value else None
                mapped_cells[canonical] = normalized if normalized else value
                if value and normalized is None:
                    issues.append(f"{canonical} {value!r} is not a decimal")
            elif canonical == "currency":
                code = value or (default_currency or "")
                if code:
                    try:
                        mapped_cells["currency"] = _check_currency(code)
                    except ValidationError:
                        mapped_cells["currency"] = code
                        issues.append(f"currency {code!r} is not ISO-3")
                else:
                    mapped_cells["currency"] = ""
            elif canonical == "type":
                kind = (value or default_type).strip().lower()
                mapped_cells["type"] = kind
                if kind and kind not in ("income", "expense", "transfer"):
                    issues.append(f"type {value!r} is not "
                                  "income/expense/transfer")
            elif canonical == "account":
                mapped_cells["account"] = value or default_account
            else:
                mapped_cells[canonical] = value
        if "currency" not in mapped_cells and default_currency:
            mapped_cells["currency"] = default_currency
        if "type" not in mapped_cells and default_type:
            mapped_cells["type"] = default_type
        if "account" not in mapped_cells and default_account:
            mapped_cells["account"] = default_account
        out_rows.append({
            "row_no": row_no,
            "mapped": mapped_cells,
            "extra": {col: cells[col] for col in unmapped},
            "issues": issues,
        })
    warnings = []
    if not confident:
        warnings.append(
            f"Delimiter {delimiter!r} was assumed; pass delimiter "
            "explicitly if columns look wrong.")
    warnings.append(f"Header row {header_note}: "
                    f"{'present' if has_header else 'absent'}.")
    if unmapped:
        warnings.append(f"Unmapped columns kept under extra: {unmapped}.")
    issue_rows = sum(1 for row in out_rows if row["issues"])
    if issue_rows:
        warnings.append(f"{issue_rows} row(s) carry issues; see row.issues.")
    table = {
        "name": name.strip(),
        "profile": profile_name,
        "dialect": {"delimiter": delimiter, "header": has_header,
                    "columns": columns},
        "mapped_columns": dict(sorted(mapped.items())),
        "unmapped_columns": unmapped,
        "rows": out_rows,
        "row_count": len(out_rows),
        "issue_rows": issue_rows,
        "warnings": warnings,
    }
    assumptions = [
        "Offline parse only: no fetch, no credentials, no live sheet access.",
        "Delimiter/header sniffing is deterministic; pass delimiter/header "
        "explicitly when the sniff looks wrong.",
        "Leading formula-guard quotes are removed on parse and re-applied "
        "on emit, so round-trips stay injection-safe.",
        "Dates parse per the profile date preference; failures stay raw "
        "with row issues instead of guessing.",
    ]
    return table, assumptions


def normalize_spreadsheet_bundle(params: dict) -> tuple:
    """Normalize several CSV exports with one shared profile/mapping.

    Params: {files: [{name, csv_text}], profile?, delimiter?, header?,
    mapping?, defaults?}. One bad file never kills the rest: failures
    are reported per file under error. Returns (bundle, assumptions).
    """
    if not isinstance(params, dict):
        raise ValidationError("params must be an object.")
    files = params.get("files")
    if not isinstance(files, list) or not files:
        raise ValidationError("files must be a non-empty list.")
    shared = {key: params[key] for key in
              ("profile", "delimiter", "header", "mapping", "defaults")
              if key in params}
    results = []
    combined = []
    for pos, entry in enumerate(files):
        if not isinstance(entry, dict):
            raise ValidationError(f"files[{pos}] must be an object.")
        file_name = entry.get("name", "file_%d" % pos)
        try:
            table, _ = normalize_spreadsheet_table(
                {**shared, "csv_text": entry.get("csv_text"),
                 "name": file_name})
        except ValidationError as exc:
            results.append({"name": file_name, "ok": False,
                            "error": exc.code, "message": exc.message})
            continue
        results.append({"name": file_name, "ok": True,
                        "row_count": table["row_count"],
                        "issue_rows": table["issue_rows"],
                        "table": table})
        for row in table["rows"]:
            combined.append({**row, "source": file_name})
    succeeded = sum(1 for item in results if item["ok"])
    bundle = {
        "files": results,
        "succeeded": succeeded,
        "failed": len(results) - succeeded,
        "combined_rows": combined,
        "combined_count": len(combined),
    }
    assumptions = [
        "Each file parses independently with the shared profile, mapping, "
        "and defaults; per-file failures never drop the rest.",
        "combined_rows concatenates every parsed file in order, stamped "
        "with its source name.",
    ]
    return bundle, assumptions


def emit_spreadsheet_csv(rows: Any, columns: Any = None,
                         delimiter: str = ",",
                         bom: bool = False) -> str:
    """Render flat row dicts as formula-safe CSV text.

    Columns default to first-seen order across rows. Cells starting with
    = + - @ (or full-width twins) gain a leading quote so spreadsheet
    apps never execute them. Set bom=True only for legacy Excel imports.
    """
    if delimiter not in SPREADSHEET_DELIMITERS:
        raise ValidationError("delimiter must be one of comma, semicolon, "
                              "tab, pipe.")
    if not isinstance(rows, list):
        raise ValidationError("rows must be a list.")
    if columns is not None:
        if not isinstance(columns, list) or not all(
                isinstance(col, str) for col in columns):
            raise ValidationError("columns must be a list of strings.")
    else:
        columns = []
        for row in rows:
            if not isinstance(row, dict):
                raise ValidationError("rows[%d] must be an object.")
            for key in row:
                if key not in columns:
                    columns.append(key)
    for pos, row in enumerate(rows):
        if not isinstance(row, dict):
            raise ValidationError(f"rows[{pos}] must be an object.")
    output = io.StringIO()
    if bom:
        output.write("\ufeff")
    writer = csv.writer(output, lineterminator="\n")
    writer.writerow([_spreadsheet_guard(str(col)) for col in columns])
    for row in rows:
        writer.writerow([_spreadsheet_guard(
            "" if row.get(col) is None else str(row.get(col)))
            for col in columns])
    return output.getvalue()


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
    if command == "spreadsheet_parse":
        table, assumptions = normalize_spreadsheet_table(params)
        return "MULTI", {"summary": {"note": "spreadsheet parsed",
                                     "table": table}}, assumptions
    if command == "spreadsheet_bundle":
        bundle, assumptions = normalize_spreadsheet_bundle(params)
        return "MULTI", {"summary": {"note": "spreadsheet bundle parsed",
                                     "bundle": bundle}}, assumptions
    raise ValidationError(f"Unknown provider command {command!r}.")


PROVIDER_COMMANDS = {
    "mcp_normalize": "Parse an MCP tool result into records.",
    "mcp_conversation": "Validate user-stated facts into records.",
    "mcp_scope": "Check read/write scope for an operation.",
    "mcp_freshness": "Turn sync metadata into freshness warnings.",
    "spreadsheet_parse": "Normalize one CSV export into a table.",
    "spreadsheet_bundle": "Normalize several CSV exports with one mapping.",
}
