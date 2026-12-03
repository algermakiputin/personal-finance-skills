# Methodology — Personal Finance Router

How the router turns a money question into the right guidance.

## 1. Classify first, always with the script

Run `scripts/route.py route` with the user's words as `{"query": ...}`
before answering. The classifier is deterministic: same query, same
route. It scores each of the 16 skills by distinct keyword hits
(case-insensitive, word-boundary matched) and returns the top skill,
confidence, and scored alternates.

## 2. Confidence handling

- `high` (top skill has 2+ hits and leads outright): route silently.
- `medium` (top skill has 1+ hits): route, and name the best
  alternate in one line ("Closest second: ...").
- `low` (no keyword hit anywhere): do not guess. Ask exactly one
  clarifying question, then re-run the classifier on the reply.
- Ties resolve to the earliest skill in the classifier's table
  order, which is most-specific-first; note the tie in one line.

## 3. Guide from the condensed playbook

Once routed, follow that skill's entry in
`references/routing-table.md`: run its intake, steps, and verdict
format. Keep intake minimal (amounts, frequencies, currency, labels)
and refuse credentials, per `references/safety.md`.

## 4. Multi-intent requests

Split on topics ("and", separate questions, separate goals), run the
classifier once per topic, and answer each under its own skill label
in the user's order. Shared figures (income, currency) carry across
sections; never ask twice for the same fact.

## 5. Estimation discipline

Router-direct figures are ESTIMATES unless a specialist skill's
engine produced them. Label them as such, show the one-line math,
and escalate to the specialist install whenever the user needs
exact schedules, simulations, or tracked history.
