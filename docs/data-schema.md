# Financial Data Schema v1

Portable, versioned record layout for Personal Finance Skills. The schema is
independent of any backend: it lives in plain JSON/CSV files the user owns,
and both skills plus the `finance_core` engine read and write exactly this
shape.

Verification date: 2026-12-02. Hunter Vault format notes below were read
from the Hunter Vault app source (`src/app/lib/backup-utils.ts`,
`src/app/lib/cloud/cloud-schema.ts`,
`src/app/feature/reports/data/export-csv.ts`,
`src/app/feature/smart-import/`) — compatibility targets, not dependencies.

## Workspace layout (`my-finances/`)

```text
my-finances/
├── manifest.json        # schema_version, revision, timestamps, history
├── profile.json         # display name, home currency, country
├── accounts.json        # [{id, name, type, currency, opening_balance, ...}]
├── transactions.csv     # id,type,date,description,amount,currency,...
├── categories.json      # [{id, name, kind}]
├── budgets.json         # [{id, name, period, currency, lines[]}]
├── debts.json           # [{id, name, currency, balance, apr, ...}]
├── debt-payments.json   # [{id, debt_id, transaction_id, date, amount, ...}]
├── savings-goals.json   # [{id, name, currency, target/current, ...}]
├── recurring-bills.json # [{id, name, currency, amount, due_day, ...}]
├── import-review.json   # staged CSV rows awaiting approval
└── reports/             # generated reports (derived, never source data)
```

The workspace directory is separate from the installed skill. Never save
personal financial data inside the skill repository.

## Conventions

- **IDs** are caller-supplied or UUID hex strings (<=64 chars). Replaying an
  add operation with an existing id returns the original record
  (`duplicate: true`) instead of double-recording.
- **Money** is a decimal string (`"1234.56"`), never float. Each record
  carries its own 3-letter `currency` code. Currencies are never converted
  or summed across codes; per-currency grouping is the only aggregation.
- **Dates** are `YYYY-MM-DD` real calendar dates; months are `YYYY-MM`.
- **Revisions**: every mutating op increments `manifest.revision` and
  appends a capped history entry (50). File saves take an optional
  `expected_revision`; a mismatch raises `stale_workspace` and nothing is
  written. The assistant's chat memory is never authoritative — the
  revision counter is.
- **Backups**: file saves keep the previous revision under
  `.backups/rev-<n>-<utc>/` (newest 5). Writes are atomic per file
  (tmp + rename), manifest last, so an interrupted save keeps the last
  consistent revision detectable.
- **Limits**: 20,000 transactions, 5 MiB per file, 2,000 chars per cell.

## Transaction types

| Type | Meaning | Totals |
|---|---|---|
| `income` | Money in, one `account_id` | Income totals |
| `expense` | Money out, one `account_id`, optional category/debt link | Spending totals |
| `transfer` | Money moved, `from_account_id` + `to_account_id` | Excluded from income/spending |

Account balance = opening + income − expenses − transfers_out +
transfers_in, per account. Same-currency legs only; cross-currency moves
must be recorded as two explicit records with a stated rate.

## Debt payments (no double-counting)

`record_debt_payment` writes **two linked records for one event**:

1. An `expense` transaction (keeps the account balance and cash flow
   right), linked via `debt_id`.
2. A `debt_payments` entry (keeps the payoff history right) that also
   reduces `debts[].balance` (floored at zero).

Reports must never add the expense leg and the payment log together. The
payment is applied fully to the balance; principal/interest splits are
unknown unless the lender states them.

## Import review

CSV imports never write to `transactions` directly. They produce
`import_review` items marked `ready`, `needs_review` (with reasons), or
`duplicate` (fingerprint match on date/amount/currency/account/
description). `commit_import` moves approved items only; duplicates and
unreviewed items stay queued unless explicitly forced. Uploaded files are
untrusted data: cell text is never executed, and formula-looking cells
are neutralized on export (`'=` guard) and restored on load.

## Hunter Vault compatibility

- `ledger_export` CSV uses the Hunter Vault report layout
  (`Date,Type,Description,Amount,Currency`, income positive / expenses
  negative), so exports open cleanly next to app exports. Transfers are
  listed once as `transfer` with a positive amount (never two legs).
- `ledger_import` auto-detects that layout (signed amounts) and otherwise
  takes an explicit column mapping plus `date_format` (ISO/MDY/DMY) and
  debit/credit pairs.
- Hunter Vault app backups are versioned JSON (`backup-utils.ts`, up to
  v10 at time of reading) with per-record `currencyCode` and no amount
  conversion — the same rules this schema follows. Field names differ
  (app uses Dexie/Cloud envelopes), so app backups are a *migration
  source* via `ledger_migrate`-style mapping, not a drop-in file.

## Schema evolution

`schema_version` 1 is current. The engine migrates v0
(`{"transactions": [...]}` bank-style rows) forward, validates v1 as-is,
and rejects anything newer with `unsupported_schema` — it never guesses
at unknown fields. Future versions must ship a documented migration that
preserves ids, amounts, currencies, and history.
