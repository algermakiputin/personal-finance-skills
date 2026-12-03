# Snapshot Journal

A steady cadence for `net-worth-tracker`. Wealth moves slowly;
the journal keeps the trend honest.

1. **Pick a rhythm.** Monthly or quarterly, same day each time.
2. **List assets.** Account balances as of that day, per currency.
3. **List debts.** Balances owed as of that day, per currency.
4. **Log the snapshot.** `{as_of, assets_total, debts_total,
   currency}` — one chain per currency.
5. **Read the delta.** Change and change percent since the last
   snapshot; flat quarters are normal.
6. **Explain big moves.** `period_compare` on surrounding months
   when a delta surprises.

Rules of thumb:

- Currencies are never converted. Mixed reports say MULTI and
  keep each code separate.
- Snapshots are dated facts — never backfill or smooth them.
- Debt paydown raises net worth exactly like saving does; say so
  when the delta comes from smaller debts.
