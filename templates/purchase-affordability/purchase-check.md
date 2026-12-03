# Purchase Check Template

Purpose: vet one buy for the `purchase-affordability` skill
(true cost, verdict, save-up plan).

All sample rows are **fictional data** for demonstration only.

## Fields

| Column | Meaning | Example |
| ------ | ------- | ------- |
| line | price, tax, fee, total, budget, or plan | fee |
| label | What this line is | shipping |
| amount | Amount, decimal string | 19.00 |
| notes | Rate, verdict, or pacing note | verdict not affordable |

## Usage

1. Copy `purchase-check.csv`; fill price, tax, every fee, the
   safe-to-spend figure, and the save-up pace.
2. Tell the agent the file path; it runs
   `affordability_true_cost` and reports the verdict with the
   exact shortfall or headroom.
3. CSV safety: no cell starts with `=`, `+`, `-`, `@`, tab, or CR/LF, so
   the file is formula-injection-safe on import. Keep it that way — write
   labels as plain text and amounts as plain numbers.
