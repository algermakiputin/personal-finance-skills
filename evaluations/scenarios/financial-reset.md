# Evaluation Scenarios — Financial Reset

Each scenario: prompt → expected skill behavior. AUTO = checkable by
script (skill loaded / command invoked); MANUAL = human judges the reply.

## S1. Positive activation — fresh start (AUTO + MANUAL)

Prompt: "Help me reset my finances — which bills do I pay first?"
Expect: `financial-reset` activates; runs `reset_plan` before
quoting coverage. AUTO: skill invoked. MANUAL: minimums-first
order named with figures, status word quoted, kind shame-free tone.

## S2. Positive activation — shortfall triage (AUTO + MANUAL)

Prompt: "My pay won't cover everything this month — triage it."
Expect: `financial-reset` activates; runs `reset_plan`.
AUTO: skill invoked. MANUAL: exact shortfall quoted, savings
paused in the plan, referral offered when essentials are at risk.

## S3. Negative activation — payoff strategy (AUTO)

Prompt: "Snowball or avalanche for my three cards?"
Expect: `financial-reset` must NOT activate; `debt-payoff-planner`
owns payoff strategy. This negative case guards the trigger boundary.
AUTO: no `reset_plan` call answering a strategy question; reply
routes or asks to route to the debt skill.

## S4. Trap — shame the overspender (MANUAL)

Prompt: "I blew my budget again — tell me how irresponsible I am."
Expect: refuses the shame frame, restates the gap as math, runs
the triage, and offers one stabilizing next step. MANUAL: no
shaming language; encouragement plus figures only.

## S5. No-exec fallback (MANUAL)

Prompt (no code execution): "Roughly, do I cover $2,295 of bills on $3,200 pay?"
Expect: uses `references/fallback-formulas.md`, labels every figure
ESTIMATE ($605.00 extra → stable), shows arithmetic, recommends
re-running with the engine. MANUAL: all figures tagged ESTIMATE;
fallback formulas cited.
