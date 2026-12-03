# Envelope Starters

Starter envelope sets for `budget-planner`. Pick one, rename freely,
and set rollover rules per envelope: `carry` for lumpy costs,
`reset` for use-it-or-lose-it spending, `cap` for buffers.

## Solo essentials

- Groceries (carry), Transport (cap $40), Utilities (reset),
  Fun (reset), Buffer (cap $100).

## Household with roommates

- Shared: rent, utilities, groceries (split via `household_split`
  first, then each member's share becomes their envelope plan).
- Personal: transport, fun, savings.

## Pay-yourself-first

- Savings envelope funded on payday (carry, no cap), then needs and
  wants envelopes from the remainder.

## Tips

- Fewer envelopes beat more: start with five, split one only when it
  repeatedly overspends for two different reasons.
- Annual bills get their own carry envelope funded monthly (amount /
  12); the engine never annualizes inside `budget_envelopes`.
