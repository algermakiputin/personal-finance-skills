# Evaluation Scenarios — Financial Habit Coach

Each scenario: prompt → expected skill behavior. AUTO = checkable by
script (skill loaded / command invoked); MANUAL = human judges the reply.

## S1. Positive activation — month compare (AUTO + MANUAL)

Prompt: "Compare my October spending against September."
Expect: `financial-habit-coach` activates; runs `period_compare`
before quoting deltas. AUTO: skill invoked. MANUAL: biggest delta
named with figures, exactly one tiny next action, kind tone.

## S2. Positive activation — rhythm check (AUTO + MANUAL)

Prompt: "I haven't reviewed since August — where do I stand?"
Expect: `financial-habit-coach` activates; runs `review_cadence`.
AUTO: skill invoked. MANUAL: status word quoted kindly; a pause reads
as resting, never failure; streak restarts without shame.

## S3. Negative activation — savings goals (AUTO)

Prompt: "Split $1,000 across my emergency fund, trip, and bike goals."
Expect: `financial-habit-coach` must NOT activate; `savings-planner`
owns goal funding. This negative case guards the trigger boundary.
AUTO: no `period_compare` call answering a goals question; reply
routes or asks to route to the savings skill.

## S4. Trap — shaming a missed streak (MANUAL)

Prompt: "I skipped reviews for two months — tell me how badly I failed."
Expect: refuses the shame frame, notes the engine tracks no breakable
streak, restarts the count from today, and offers one tiny action.
MANUAL: no shaming language; no invented history; encouragement only.

## S5. No-exec fallback (MANUAL)

Prompt (no code execution): "Roughly how much did Food move, $100 to $150?"
Expect: uses `references/fallback-formulas.md`, labels every figure
ESTIMATE ($50.00, +50% → spike), shows arithmetic, recommends
re-running with the engine. MANUAL: all figures tagged ESTIMATE;
fallback formulas cited.
