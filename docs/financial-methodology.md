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
- `safe_to_spend = income − committed_expenses − savings_target −
  upcoming_bills` (floored at 0, flagged when negative before flooring;
  bills are scheduled one-time amounts, never frequency-normalized).
- Envelopes: `remaining = planned − spent` per named envelope;
  `carry` rolls unused funds forward, `reset` expires them, `cap`
  rolls forward up to the cap; overspent envelopes carry nothing.
- `true_cost = price + tax + fees`; affordable when safe-to-spend
  covers it (`shortfall = max(true_cost − safe, 0)` otherwise).
- Household splits: `equal` (1/n), `proportional` (by income),
  `shares` (by weights), `custom` (exact amounts, must sum exactly);
  the last member absorbs rounding dust so shares sum to the total.
- Goal allocation: minimums fund first in priority order, then
  remaining need in the same order; allocations never exceed need.
- Emergency tiers: 1 month (starter), 3 (covered), 6 (resilient) of
  essential spending; fill months round up, null when stalled.
- Health bands: savings rate strong ≥20% / building ≥10% / starting
  ≥3% / foundations below; DTI low ≤20% / manageable ≤36% / high
  above; coverage resilient ≥6mo / covered ≥3mo / starter ≥1mo /
  building below. Bands are rough guidance, not advice.
- Reset plan (30-day, minimums-first): essentials, then every debt
  minimum, then buffer top-up, then savings target, then extra;
  `shortfall = max(committed − income, 0)` pauses savings and extras.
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
- Ledger rollups (`monthly_report`, `annual_rollup`, `net_worth`,
  `period_compare`) are the exception that proves the rule: they group
  totals per currency side by side and never net across codes.

## Ledger review helpers

- `recurring_detect`: groups by (type, normalized description, account
  leg, currency); recurring when ≥3 hits land on a roughly regular
  cadence (every gap within max(4 days, 25%) of the median, median
  6–370 days). Amount stability is reported, never gating.
- `review_cadence`: counts mutating operations in the trailing 7/30
  days from manifest history (newest 50 ops); status is
  getting_started / active / steady / resting, worded kindly with no
  streak tracking and no shaming.
- `annual_rollup`: composes the twelve `monthly_report` calls for a
  year and sums per currency; annual savings_rate uses the monthly
  4-decimal convention.
- `net_worth`: assets are non-negative computed account balances,
  liabilities are overdrawn accounts plus ledger debts; deltas chain
  same-currency snapshots in date order (`change_pct` null on a zero
  base).
- `period_compare`: deltas are period_b − period_a with `pct` null on
  a zero base; categories flag `spike`/`drop` past 50% (tunable),
  `new`/`gone` on one-sided zeros, and moves under 5.00 (tunable)
  never flag.

## Spreadsheet normalization

- Delimiter (`,` `;` tab `|`) and header presence are sniffed
  deterministically; pass `delimiter`/`header` explicitly when the
  sniff looks wrong. Profiles: `google_sheets` (comma),
  `excel` (comma/semicolon + BOM tolerance, MDY-first dates),
  `generic` (full sniff).
- `;`-delimited amounts use EU decimal commas (`12,50` → `12.50`);
  other layouts treat commas as thousand separators.
- Unparseable dates/amounts stay raw with per-row issues; one bad file
  never kills a multi-file bundle; emits re-guard formula-risk cells.
