"""Shared money primitives: Decimal parsing, rounding, currency guard, errors.

Standard library only.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from decimal import (
    Decimal,
    InvalidOperation,
    ROUND_DOWN,
    ROUND_HALF_EVEN,
    ROUND_HALF_UP,
    ROUND_UP,
)
from typing import Any, Mapping, Sequence

__all__ = [
    "FinanceError",
    "ValidationError",
    "CurrencyMismatchError",
    "NonAmortizingError",
    "RoundingConfig",
    "parse_amount",
    "quantize",
    "check_currency",
    "to_str",
    "ROUNDING_MODES",
]

ROUNDING_MODES = {
    "HALF_UP": ROUND_HALF_UP,
    "HALF_EVEN": ROUND_HALF_EVEN,
    "DOWN": ROUND_DOWN,
    "UP": ROUND_UP,
}


class FinanceError(Exception):
    """Base error with a machine-readable code."""

    code = "finance_error"

    def __init__(self, message: str):
        super().__init__(message)
        self.message = message


class ValidationError(FinanceError):
    code = "validation_error"


class CurrencyMismatchError(FinanceError):
    code = "currency_mismatch"


class NonAmortizingError(FinanceError):
    code = "non_amortizing"


@dataclass(frozen=True)
class RoundingConfig:
    """Explicit rounding configuration (no implicit float rounding)."""

    mode: str = "HALF_UP"
    places: int = 2

    def __post_init__(self):
        if self.mode not in ROUNDING_MODES:
            raise ValidationError(
                f"Unknown rounding mode {self.mode!r}; expected one of {sorted(ROUNDING_MODES)}."
            )
        if not isinstance(self.places, int) or not 0 <= self.places <= 4:
            raise ValidationError("Rounding places must be an integer 0-4.")

    @property
    def quantum(self) -> Decimal:
        return Decimal(1).scaleb(-self.places)

    def quantize(self, value: Decimal) -> Decimal:
        return value.quantize(self.quantum, rounding=ROUNDING_MODES[self.mode])

    @classmethod
    def from_mapping(cls, data: Mapping[str, Any] | None) -> "RoundingConfig":
        if data is None:
            return cls()
        if not isinstance(data, Mapping):
            raise ValidationError("Rounding config must be an object.")
        mode = data.get("mode", "HALF_UP")
        places = data.get("places", 2)
        if not isinstance(mode, str):
            raise ValidationError("Rounding mode must be a string.")
        if isinstance(places, bool) or not isinstance(places, int):
            raise ValidationError("Rounding places must be an integer 0-4.")
        return cls(mode=mode, places=places)

    def describe(self) -> dict:
        return {"mode": self.mode, "places": self.places}


DEFAULT_ROUNDING = RoundingConfig()


def parse_amount(value: Any, *, name: str, allow_negative: bool = False) -> Decimal:
    """Parse a money amount strictly: str/int/Decimal only, never float."""
    if isinstance(value, bool) or isinstance(value, float):
        raise ValidationError(
            f"{name} must be a decimal string (e.g. \"1234.56\"), not float/bool."
        )
    if isinstance(value, int):
        result = Decimal(value)
    elif isinstance(value, Decimal):
        result = value
    elif isinstance(value, str):
        text = value.strip()
        if not text:
            raise ValidationError(f"{name} must be a non-empty decimal string.")
        try:
            result = Decimal(text)
        except InvalidOperation:
            raise ValidationError(f"{name} is not a valid decimal: {value!r}.")
    else:
        raise ValidationError(f"{name} must be a decimal string, int, or Decimal.")
    if not result.is_finite():
        raise ValidationError(f"{name} must be finite.")
    if result < 0 and not allow_negative:
        raise ValidationError(f"{name} must be >= 0, got {value!r}.")
    return result


def quantize(value: Decimal, rounding: RoundingConfig | None = None) -> Decimal:
    rounding = rounding or DEFAULT_ROUNDING
    return rounding.quantize(value)


def to_str(value: Decimal) -> str:
    return format(value, "f")


def check_currency(items: Sequence[Mapping[str, Any]], declared: str | None) -> str:
    """Enforce the no-silent-FX guard.

    Returns the single effective currency code, or raises
    CurrencyMismatchError when codes disagree.
    """
    codes = set()
    for i, item in enumerate(items):
        code = item.get("currency") if isinstance(item, Mapping) else None
        if code is None:
            continue
        if not isinstance(code, str) or not code.strip():
            raise ValidationError(f"Item {i} has an invalid currency code.")
        codes.add(code.strip().upper())
    if declared is not None:
        if not isinstance(declared, str) or not declared.strip():
            raise ValidationError("Declared currency must be a non-empty string.")
        codes.add(declared.strip().upper())
    if len(codes) > 1:
        raise CurrencyMismatchError(
            f"Mixed currencies {sorted(codes)} with no FX rate: convert explicitly first."
        )
    if len(codes) == 1:
        return next(iter(codes))
    return "USD"


@dataclass
class Assumptions:
    """Human-readable assumption list attached to every response."""

    items: list = field(default_factory=list)

    def add(self, text: str) -> None:
        self.items.append(text)

    def as_list(self) -> list:
        return list(self.items)
