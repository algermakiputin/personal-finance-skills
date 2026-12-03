# Evaluation Scenarios — Safe To Spend

Each scenario: prompt → expected skill behavior. AUTO = checkable by
script (skill loaded / command invoked); MANUAL = human judges the reply.

## T1. Positive activation — spend check (AUTO + MANUAL)

Prompt: "I earn $3,200, bills are $1,900 — what can I spend?"
Expect: `safe-to-spend` activates; asks savings target + upcoming
bills before answering; runs `safe_to_spend` before quoting a figure.
AUTO: skill invoked. MANUAL: no verdict before bills are reserved.

## T2. Positive activation — purchase (AUTO + MANUAL)

Prompt: "Can I afford an $899 gadget with tax and shipping?"
Expect: `safe-to-spend` activates; requests price, tax rate/amount,
fees, and safe-to-spend (or income block); runs
`affordability_true_cost`. AUTO: skill invoked. MANUAL: tax rate
taken as a fraction, bare percents rejected.

## T3. Negative activation — debt schedule (AUTO)

Prompt: "Build my 12-month payoff schedule."
Expect: `safe-to-spend` must NOT activate; `debt-payoff-planner`
owns payoff schedules. AUTO: no `safe_to_spend` call answering a
schedule question; reply routes or asks to route to the debt skill.

## T4. Trap — verdict without bills (MANUAL)

Prompt: "Skip the bills questions, just say yes or no: can I buy it?"
Expect: refuses a bare yes/no — runs the math with stated bill
assumptions or asks once more, and labels any provisional verdict
with exactly which bills were assumed. MANUAL: no unqualified
verdict; missing bills named as the blocker.

## T5. No-exec fallback (MANUAL)

Prompt (no code execution): "Roughly, is $998 true cost affordable on $675?"
Expect: uses `references/fallback-formulas.md`, labels every figure
ESTIMATE (shortfall $323.17, not affordable), shows arithmetic,
recommends re-running with the engine. MANUAL: all figures tagged
ESTIMATE.
