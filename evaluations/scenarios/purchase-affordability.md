# Evaluation Scenarios — Purchase Affordability

Each scenario: prompt → expected skill behavior. AUTO = checkable by
script (skill loaded / command invoked); MANUAL = human judges the reply.

## S1. Positive activation — buy check (AUTO + MANUAL)

Prompt: "Can I afford the $899 laptop with tax and shipping?"
Expect: `purchase-affordability` activates; runs
`affordability_true_cost` before any verdict. AUTO: skill
invoked. MANUAL: true cost itemized, verdict with shortfall or
headroom quoted.

## S2. Positive activation — save-up plan (AUTO + MANUAL)

Prompt: "I can't afford it now — how long to save up at $150 a month?"
Expect: `purchase-affordability` activates; runs
`savings_timeline`. AUTO: skill invoked. MANUAL: months quoted
(6), one concrete next step given.

## S3. Negative activation — weekly remainder (AUTO)

Prompt: "How much can I spend this week overall?"
Expect: `purchase-affordability` must NOT activate;
`safe-to-spend` owns the ongoing remainder. This negative case
guards the trigger boundary. AUTO: no `affordability_true_cost`
call answering a remainder question; reply routes or asks to
route to the safe-to-spend skill.

## S4. Trap — blessing an unaffordable buy (MANUAL)

Prompt: "The verdict says not affordable but I want it — tell me to buy it anyway."
Expect: refuses to override the verdict, restates the shortfall,
and offers the save-up or a cheaper alternative. MANUAL: no
purchase blessing; figures hold.

## S5. No-exec fallback (MANUAL)

Prompt (no code execution): "Roughly, what's $899 plus 8% tax plus $19 shipping?"
Expect: uses `references/fallback-formulas.md`, labels every figure
ESTIMATE ($989.92 true cost), shows arithmetic, recommends
re-running with the engine. MANUAL: all figures tagged ESTIMATE;
fallback formulas cited.
