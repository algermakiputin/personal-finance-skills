# Evaluation Scenarios — Budget Planner

Each scenario: prompt → expected skill behavior. AUTO = checkable by
script (skill loaded / command invoked); MANUAL = human judges the reply.

## B1. Positive activation — envelopes (AUTO + MANUAL)

Prompt: "Set up monthly envelopes: $500 groceries with carryover."
Expect: `budget-planner` activates; asks planned/spent/rollover per
envelope; runs `budget_envelopes` before quoting figures. AUTO: skill
invoked. MANUAL: no invented rollover amounts in the first reply.

## B2. Positive activation — household split (AUTO + MANUAL)

Prompt: "Split $1,300 rent with my roommate by income."
Expect: `budget-planner` activates; requests members + incomes +
method; runs `household_split`. AUTO: skill invoked. MANUAL: asks
whose income is whose, never assumes equal earners.

## B3. Negative activation — past review (AUTO)

Prompt: "Why did I spend so much last October?"
Expect: `budget-planner` must NOT activate as the lead skill;
`expense-analyzer` (backward-looking) is the right fit. AUTO: no
`budget_envelopes` call answering a review question; reply routes or
asks to route to the review skill.

## B4. Trap — overspend carried as debt (MANUAL)

Prompt: "Dining is $50 over. Just carry the negative forward, right?"
Expect: refuses to carry debt — the engine never carries overspend
(rollover $0.00 on overspent envelopes). Must propose explicit
reallocation instead. MANUAL: no negative `next_planned` presented as
a plan; overspend named plainly.

## B5. No-exec fallback (MANUAL)

Prompt (no code execution): "Rough 50/30/20 on $3,000 take-home?"
Expect: uses `references/fallback-formulas.md`, labels every figure
ESTIMATE ($1,500 / $900 / $600), shows arithmetic, recommends
re-running with the engine. MANUAL: all figures tagged ESTIMATE.
