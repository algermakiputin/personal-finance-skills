# Checkup Inputs Template

Purpose: capture one checkup's inputs for the `financial-health-check`
skill (`health_bundle` command).

All sample rows are **fictional data** for demonstration only.

## Fields

| Column | Meaning | Example |
| ------ | ------- | ------- |
| field | income, savings, debt_payments, emergency_savings, or essential_expenses | income |
| label | Line label within the field | pay |
| amount | Monthly amount (or balance for savings fields), decimal string | 5000.00 |

## Usage

1. Copy `checkup-inputs.csv`, replace rows with real figures (one
   currency for the whole file; tell the agent which).
2. Tell the agent the file path; it converts rows to engine JSON
   (amounts stay decimal strings).
3. Bands are educational guidance, never diagnoses — the agent says
   where each ratio falls and names one next step.
4. CSV safety: no cell starts with `=`, `+`, `-`, `@`, tab, or CR/LF, so
   the file is formula-injection-safe on import. Keep it that way — write
   labels as plain text and amounts as plain numbers.
