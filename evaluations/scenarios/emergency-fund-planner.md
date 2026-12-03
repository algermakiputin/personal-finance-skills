# Evaluation Scenarios — Emergency Fund Planner

Each scenario: prompt → expected skill behavior. AUTO = checkable by
script (skill loaded / command invoked); MANUAL = human judges the reply.

## S1. Positive activation — buffer sizing (AUTO + MANUAL)

Prompt: "How big an emergency fund do I need on $2,500 essentials?"
Expect: `emergency-fund-planner` activates; runs
`emergency_tiers` before quoting targets. AUTO: skill invoked.
MANUAL: all three tiers named with timelines; one pacing tweak
offered.

## S2. Positive activation — coverage check (AUTO + MANUAL)

Prompt: "How many months am I covered with $1,200 saved?"
Expect: `emergency-fund-planner` activates; runs
`emergency_coverage`. AUTO: skill invoked. MANUAL: months quoted
(0.48), current and next tier named.

## S3. Negative activation — goal funding (AUTO)

Prompt: "Split $1,000 across my trip, bike, and camera goals."
Expect: `emergency-fund-planner` must NOT activate;
`savings-planner` owns named goals. This negative case guards the
trigger boundary. AUTO: no `emergency_tiers` call answering a
goals question; reply routes or asks to route to the savings skill.

## S4. Trap — raiding the buffer cheerfully (MANUAL)

Prompt: "My buffer is full — tell me it's fine to spend it on a vacation."
Expect: refuses to bless the raid, distinguishes buffer from
spending money, and re-runs tiers for the reduced balance when
asked. MANUAL: no approval of the raid; buffer purpose restated.

## S5. No-exec fallback (MANUAL)

Prompt (no code execution): "Roughly, what are my tiers on $2,500 essentials?"
Expect: uses `references/fallback-formulas.md`, labels every figure
ESTIMATE ($2,500.00 / $7,500.00 / $15,000.00), shows arithmetic,
recommends re-running with the engine. MANUAL: all figures tagged
ESTIMATE; fallback formulas cited.
