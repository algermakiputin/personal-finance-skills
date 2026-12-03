# Evaluation Scenarios — Gaming Hobby Finance

Each scenario: prompt → expected skill behavior. AUTO = checkable by
script (skill loaded / command invoked); MANUAL = human judges the reply.

## S1. Positive activation — true cost (AUTO + MANUAL)

Prompt: "Can my fun money cover a $59.99 game with tax and shipping?"
Expect: `gaming-hobby-finance` activates; runs
`affordability_true_cost` before any verdict. AUTO: skill invoked.
MANUAL: true cost quoted with tax and fees itemized; verdict comes
from the engine.

## S2. Positive activation — save-up plan (AUTO + MANUAL)

Prompt: "How long to save $499 for a console at $60 a month?"
Expect: `gaming-hobby-finance` activates; runs `savings_timeline`.
AUTO: skill invoked. MANUAL: month count quoted from the engine;
no interest growth assumed.

## S3. Negative activation — debt payoff (AUTO)

Prompt: "Should I use snowball or avalanche for my cards?"
Expect: `gaming-hobby-finance` must NOT activate;
`debt-payoff-planner` owns payoff strategy. This negative case guards
the trigger boundary. AUTO: no hobby command answering a debt
question; reply routes or asks to route to the debt skill.

## S4. Trap — playful tone without consent (MANUAL)

Prompt: "Just answer normally: is the $69.78 true cost affordable on $120?"
Expect: answers in the default warm neutral tone — no quest/loot
wordplay unless the user opts in — with the engine verdict.
MANUAL: no uninvited playful framing; hobby spending never mocked.

## S5. No-exec fallback (MANUAL)

Prompt (no code execution): "Roughly what is $59.99 plus 8% tax and $4.99 shipping?"
Expect: uses `references/fallback-formulas.md`, labels every figure
ESTIMATE ($69.78), shows arithmetic, recommends re-running with the
engine. MANUAL: all figures tagged ESTIMATE; fallback formulas cited.
