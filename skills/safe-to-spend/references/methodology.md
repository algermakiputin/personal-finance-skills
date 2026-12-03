# Methodology — Safe To Spend

Formulas implemented by the vendored engine. All money uses Decimal with
explicit rounding (default HALF_UP, 2 places).

## Normalization

`monthly = amount × periods_per_year / 12`, with weekly=52, biweekly=26,
semi-monthly=24, monthly=12, quarterly=4, annual=1. Each entry is rounded
after conversion; the total is the sum of rounded monthlies.

## Cash flow

`cash_flow = total_income − total_expenses`, both normalized to monthly
first. Positive = surplus, negative = deficit.

## Safe-to-spend

`safe_to_spend = income − committed − savings_target − upcoming_bills`,
floored at 0. `over_budget=true` when the raw value is negative.
Upcoming bills are scheduled one-time amounts reserved in full — never
frequency-normalized. When omitted, the formula matches the original
three-term version.

## True cost (affordability)

`true_cost = price + tax + fees`. Tax is a fraction (`tax_rate`, e.g.
`"0.0825"` for 8.25%) or a flat `tax_amount` — never both, and a rate
≥ 1 is rejected as a bare percent. The verdict is `affordable` when
safe-to-spend covers the full true cost, else `not_affordable` with a
`shortfall`. Safe-to-spend may be passed directly or derived from an
income block with the same bill-aware formula.

## Health bundle

One call composing `savings_rate`, `debt_to_income`, and
`emergency_coverage` on a single currency, each with a plain-language
band: savings strong (20%+) / building (10–20%) / starting (3–10%) /
foundations (under 3%); DTI low (≤20%) / manageable (20–36%) / high
(>36%); coverage resilient (6+ mo) / covered (3–6 mo) / starter (1–3
mo) / building (under 1 mo). Null ratios report band `unknown`.

## Currency and precision

One currency per request; mixed `currency` fields are a hard error.
Amounts are decimal strings — floats are rejected. Rounding mode/places
are configurable per request and always reported in `assumptions`.
