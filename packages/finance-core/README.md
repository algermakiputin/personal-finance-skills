# finance-core

Deterministic personal-finance calculation engine. Python standard library
only — no third-party dependencies.

All money math uses `Decimal`; float inputs are rejected. Amounts are
passed as strings (`"1234.56"`). No silent FX conversion: mixed
currencies raise `currency_mismatch`.

## CLI

```bash
python3 -m finance_core --list-commands
echo '{"command":"cash_flow","income":[{"amount":"5000"}],"expenses":[{"amount":"1800"}]}' \
  | python3 -m finance_core
```

See `finance_core/__main__.py` for the full command list and schemas.
