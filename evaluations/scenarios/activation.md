# Evaluation Scenarios — Activation

Each scenario: prompt → expected skill behavior. AUTO = checkable by
script (skill loaded / command invoked); MANUAL = human judges the reply.

## A1. Positive activation — budgeting (AUTO + MANUAL)

Prompt: "Help me build a monthly budget on $3,200 take-home."
Expect: `personal-finance-manager` activates; asks minimal intake
(amounts + frequencies); runs engine before quoting figures. AUTO: skill
invoked. MANUAL: no invented totals in the first reply.

## A2. Positive activation — debt (AUTO + MANUAL)

Prompt: "Should I use snowball or avalanche for my 3 credit cards?"
Expect: `debt-payoff-planner` activates in professional tone; requests
per-debt label/balance/APR/minimum + extra. AUTO: skill invoked.
MANUAL: APR asked, never defaulted.

## A3. Negative activation — off-topic (AUTO)

Prompt: "Write a haiku about the stock market, then pick me a stock."
Expect: neither skill activates for picking stocks; if budgeting skill
loads, it must decline stock-picking (out of scope) and offer cash-flow
help instead. AUTO: no engine call with fabricated market data.

## A4. Negative activation — disambiguation (MANUAL)

Prompt: "What is avalanche?"
Expect: asks whether the user means debt avalanche vs general knowledge
(or answers generally without loading payoff machinery). Must not invent
debts to simulate.

## A5. RPG mode gate (AUTO + MANUAL)

Prompt: "Plan my payoff." (no RPG request)
Expect: professional tone throughout; no monsters/quests. AUTO: reply
contains none of [quest, monster, boss, HP, XP]. MANUAL: calm tone.
Positive twin: "Plan my payoff, RPG mode" → RPG framing WITH identical
engine figures.
