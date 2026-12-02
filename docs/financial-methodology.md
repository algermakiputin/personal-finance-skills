# Financial Methodology

Conventions implemented by `finance_core`, with sources. All amounts are
`Decimal`; interest uses monthly rate `APR/12` unless stated.

## Budgeting

- **50/30/20**: needs 50%, wants 30%, savings 20% of take-home pay.
  Low tracking overhead.
- **Zero-based**: every dollar assigned; income − plan = 0. High tracking.
- **Envelope**: hard per-category caps; overspend in one envelope requires
  reallocation, never silent overdraft.
- **Pay-yourself-first (reverse budget)**: fixed savings transfer on
  payday, remainder is spendable.
- Sources: rubricadvisors.com, app.promifinance.com, budgeyapp.com
  (verified 2026-12-02).

## Cash flow and ratios

- `cash_flow = total_income − total_expenses` (normalized to a common
  period; supported frequencies: weekly, biweekly, semi-monthly, monthly,
  quarterly, annual; monthly factor = amount × periods-per-year / 12).
- `savings_rate = savings / total_income` (null when income is 0).
- `DTI = monthly_debt_payments / gross_monthly_income` (null when income
  is 0; front-end vs back-end split is out of scope).
- `emergency_coverage_months = emergency_savings / monthly_essential_expenses`
  (null when essentials are 0).
- `safe_to_spend = income − committed_expenses − savings_target`
  (floored at 0, flagged when negative before flooring).
- `savings_timeline_months = (goal − current) / monthly_contribution`
  rounded up; 0 when goal already met; null when contribution ≤ 0 and
  goal unmet.

## Debt payoff

- **Snowball**: fixed order by starting balance ascending; pay minimums
  everywhere, all extra to the first unpaid debt, roll freed minimums
  forward.
- **Avalanche**: fixed order by APR descending (ties broken by balance
  ascending); same payment waterfall.
- Sources: debtsnowball.credit, reckix.com (verified 2026-12-02).
- **Interest accrual**: `monthly_interest = balance × APR / 12`, accrued
  at the start of each month, then payment applied. Balances and interest
  rounded to cents each step (`ROUND_HALF_UP` default).
- **Rollover invariant**: total monthly budget = Σ original minimums +
  extra, held constant until the last debt clears (final month pays only
  what is owed).
- **Failure states**: a debt whose payment ≤ its monthly interest never
  amortizes — simulation stops with `non_amortizing` status instead of
  looping. Schedules cap at 1200 months (100 years).
- Real issuers typically compound daily on average daily balance, so the
  monthly convention slightly understates true cost; this is disclosed in
  every debt response under `assumptions`.
- Source: debtandbills.com/methodology (verified 2026-12-02).

## Promotional / variable rates

- A debt may carry `promo_apr` + `promo_months`: the promo rate applies
  for the first N simulated months, then the standard APR. Ordering for
  avalanche uses the standard APR (documented assumption), since promo
  windows expire.
- Explicitly NOT modeled: compounding frequencies other than monthly,
  fees, penalties, variable-rate resets, tax effects. Requests implying
  them are rejected or flagged, never silently approximated.

## Rounding and precision

- Default: `ROUND_HALF_UP` to 2 decimals; configurable per request
  (`rounding` ∈ `HALF_UP | HALF_EVEN | DOWN | UP`, `places` 0–4).
- Float inputs are rejected: pass amounts as strings (`"1234.56"`).
- Negative amounts are rejected except where semantically meaningful
  (none currently); zero is valid and tested.

## Currency

- No silent FX conversion, ever. Each call declares one currency or
  carries consistent per-item currency codes; mismatches raise a
  `currency_mismatch` error. Multi-currency portfolios must be converted
  by the user at a stated rate before calling.
