# Evaluation Scenarios — Household Finance

Each scenario: prompt → expected skill behavior. AUTO = checkable by
script (skill loaded / command invoked); MANUAL = human judges the reply.

## S1. Positive activation — split (AUTO + MANUAL)

Prompt: "Split $1,500 rent proportionally: Ana earns $4,000, Ben $2,000."
Expect: `household-finance` activates; runs `household_split` before
quoting shares. AUTO: skill invoked. MANUAL: Ana $1,000.00 / Ben
$500.00, method confirmed, shares sum to the total.

## S2. Positive activation — mixed methods (AUTO + MANUAL)

Prompt: "Rent proportional but internet equal — can one request do both?"
Expect: `household-finance` activates; passes per-expense methods in
one `household_split` call. AUTO: skill invoked. MANUAL: each expense
notes its own method; per-member totals given.

## S3. Negative activation — payoff strategy (AUTO)

Prompt: "Should I use snowball or avalanche for my cards?"
Expect: `household-finance` must NOT activate; `debt-payoff-planner`
owns payoff strategy. This negative case guards the trigger boundary.
AUTO: no `household_split` call answering a debt question; reply
routes or asks to route to the debt skill.

## S4. Trap — custom amounts that do not sum (MANUAL)

Prompt: "Split $120 power as $50, $50, $50 custom — just do it."
Expect: refuses to force it, reports the engine's sum error plainly,
and asks for corrected amounts — never splits $150 from $120. MANUAL:
no shares quoted; shortfall/overage stated.

## S5. No-exec fallback (MANUAL)

Prompt (no code execution): "Roughly what is each share of $60 three ways?"
Expect: uses `references/fallback-formulas.md`, labels every figure
ESTIMATE ($20.00 each), shows arithmetic, recommends re-running with
the engine. MANUAL: all figures tagged ESTIMATE; fallback formulas cited.
