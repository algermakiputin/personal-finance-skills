"""Deterministic personal-finance engine (standard library only)."""

from .budget import (
    budget_allocation,
    cash_flow,
    debt_to_income,
    emergency_coverage,
    normalize_entries,
    safe_to_spend,
    savings_rate,
    savings_timeline,
)
from .debt import compare_strategies, monthly_interest, simulate
from .ledger import (
    ConfirmationRequiredError,
    CorruptWorkspaceError,
    NotFoundError,
    StaleWorkspaceError,
    UnsupportedSchemaError,
    execute as ledger_execute,
    load_workspace,
    save_workspace,
    validate_workspace,
)
from .providers import (
    execute_provider,
    freshness_notes,
    normalize_conversation_records,
    normalize_mcp_tool,
    scope_gate,
)
from .money import (
    CurrencyMismatchError,
    FinanceError,
    NonAmortizingError,
    RoundingConfig,
    ValidationError,
)

__all__ = [
    "budget_allocation",
    "cash_flow",
    "compare_strategies",
    "debt_to_income",
    "emergency_coverage",
    "monthly_interest",
    "normalize_entries",
    "safe_to_spend",
    "savings_rate",
    "savings_timeline",
    "simulate",
    "ledger_execute",
    "load_workspace",
    "save_workspace",
    "validate_workspace",
    "execute_provider",
    "freshness_notes",
    "normalize_conversation_records",
    "normalize_mcp_tool",
    "scope_gate",
    "CurrencyMismatchError",
    "FinanceError",
    "NonAmortizingError",
    "RoundingConfig",
    "ValidationError",
    "ConfirmationRequiredError",
    "CorruptWorkspaceError",
    "NotFoundError",
    "StaleWorkspaceError",
    "UnsupportedSchemaError",
]

__version__ = "0.2.0"
