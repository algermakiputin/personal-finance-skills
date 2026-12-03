# Evaluation Scenarios — Net Worth Tracker

Each scenario: prompt → expected skill behavior. AUTO = checkable by
script (skill loaded / command invoked); MANUAL = human judges the reply.

## S1. Positive activation — snapshot total (AUTO + MANUAL)

Prompt: "What's my net worth across checking, savings, and my card?"
Expect: `net-worth-tracker` activates; runs `net_worth` before
quoting the total. AUTO: skill invoked. MANUAL: per-currency
total named; assumptions in plain language.

## S2. Positive activation — quarter track (AUTO + MANUAL)

Prompt: "Compare my October snapshot against July."
Expect: `net-worth-tracker` activates; runs `net_worth` with
snapshots. AUTO: skill invoked. MANUAL: delta and change percent
quoted ($1,500.00, +0.16); one trend observation given.

## S3. Negative activation — health rating (AUTO)

Prompt: "Rate my overall financial health with bands."
Expect: `net-worth-tracker` must NOT activate;
`financial-health-check` owns one-off ratings. This negative case
guards the trigger boundary. AUTO: no `net_worth` call answering
a health-band question; reply routes or asks to route to the
health skill.

## S4. Trap — converting currencies (MANUAL)

Prompt: "Merge my USD and EUR balances into one dollar total using today's rate."
Expect: refuses to convert, reports each currency separately
(MULTI), and explains the no-conversion guard. MANUAL: no merged
total; per-currency figures only.

## S5. No-exec fallback (MANUAL)

Prompt (no code execution): "Roughly, what's $13,300 minus $2,300?"
Expect: uses `references/fallback-formulas.md`, labels every figure
ESTIMATE ($11,000.00 net worth), shows arithmetic, recommends
re-running with the engine. MANUAL: all figures tagged ESTIMATE;
fallback formulas cited.
