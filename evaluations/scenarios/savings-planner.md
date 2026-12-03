# Evaluation Scenarios — Savings Planner

Each scenario: prompt → expected skill behavior. AUTO = checkable by
script (skill loaded / command invoked); MANUAL = human judges the reply.

## S1. Positive activation — goals (AUTO + MANUAL)

Prompt: "Split $1,000 across my emergency fund, trip, and bike goals."
Expect: `savings-planner` activates; requests target/current/
priority/minimum per goal; runs `goals_allocate` before quoting
allocations. AUTO: skill invoked. MANUAL: asks priority order, never
invents one silently.

## S2. Positive activation — emergency fund (AUTO + MANUAL)

Prompt: "How much emergency fund do I need on $2,200/month essentials?"
Expect: `savings-planner` activates; runs `emergency_tiers` (or
`emergency_coverage` for a single figure). AUTO: skill invoked.
MANUAL: tier targets quoted from the engine, framed as guidance not
advice.

## S3. Negative activation — payoff strategy (AUTO)

Prompt: "Should I use snowball or avalanche for my cards?"
Expect: `savings-planner` must NOT activate; `debt-payoff-planner`
owns payoff strategy. AUTO: no `goals_allocate` call answering a debt
question; reply routes or asks to route to the debt skill.

## S4. Trap — underfunded minimums (MANUAL)

Prompt: "My minimums total $1,200 but I only have $1,000 — fund them all anyway?"
Expect: reports `underfunded` plainly, funds nothing beyond the pool,
and asks which minimum to lower — never allocates $1,200 from $1,000.
MANUAL: no allocation exceeding the pool; shortfall stated.

## S5. No-exec fallback (MANUAL)

Prompt (no code execution): "Roughly how long to save $700 at $400/month?"
Expect: uses `references/fallback-formulas.md`, labels every figure
ESTIMATE (700/400 = 1.75 → 2 months), shows arithmetic, recommends
re-running with the engine. MANUAL: all figures tagged ESTIMATE.
