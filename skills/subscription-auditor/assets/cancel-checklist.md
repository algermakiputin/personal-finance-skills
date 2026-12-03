# Cancel Checklist

A keep-or-cancel routine for `subscription-auditor`. The agent never
cancels anything — it prepares the decision and the user acts.

1. **Confirm** the charge is real: recurring detection (3+ hits,
   regular cadence) or a matching renewal notice.
2. **Annualize** it: monthly × 12, weekly × 52 / 12, quarterly × 4.
   Yearly numbers make small charges comparable.
3. **Score usage**: used weekly (strong keep), monthly (keep if
   loved), untouched for 60+ days (cancel candidate).
4. **Check the renewal date**: `next_expected` from the engine, or
   the vendor's email. Act at least 3 days before annual renewals.
5. **Look for the trap**: free trials converting, annual plans
   renewing silently, duplicate tiers (two music apps).
6. **Decide out loud**: keep deliberately, cancel now, or park for
   30 days with a review date.

Rules of thumb:

- Rank cancel candidates by yearly savings, biggest first.
- One cancellation per session is a win — no purge pressure.
- After cancelling, re-run the audit next month to confirm the
  charge is gone.
