# Monthly Review Checklist

Run this flow with `expense-analyzer` once a month. Kind tone
throughout — the numbers inform, they never scold.

1. Import the month (`ledger_import`, review queue, `ledger_commit`
   only approved rows) or paste a CSV for `spreadsheet_parse`.
2. `period_compare` this month vs last; read every flagged category
   and ask about surprises before judging them.
3. `recurring_detect` for new subscriptions; cancel-or-keep is the
   user's call — report cost × 12 to size it.
4. `health_bundle` for the three bands; celebrate any band that
   improved, however slightly.
5. `review_cadence` to see the habit itself; resting is a valid
   status, not a failure.
6. Close with one next step, not five.

Year-end: swap step 2 for `annual_rollup` and step 4 for `net_worth`
with snapshots, then seed next year's plan.
