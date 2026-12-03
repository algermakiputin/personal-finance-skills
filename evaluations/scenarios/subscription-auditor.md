# Evaluation Scenarios — Subscription Auditor

Each scenario: prompt → expected skill behavior. AUTO = checkable by
script (skill loaded / command invoked); MANUAL = human judges the reply.

## S1. Positive activation — audit (AUTO + MANUAL)

Prompt: "Audit my subscriptions — here is my ledger, what repeats?"
Expect: `subscription-auditor` activates; runs `recurring_detect`
before naming subscriptions. AUTO: skill invoked. MANUAL: only
engine-confirmed groups called recurring; cadence and next-expected
dates quoted.

## S2. Positive activation — renewal (AUTO + MANUAL)

Prompt: "When does my $99 annual CloudVault plan renew?"
Expect: `subscription-auditor` activates; runs `recurring_detect`
(or reads the subscription list) before quoting a date. AUTO: skill
invoked. MANUAL: date comes from the engine, framed as expected, not
guaranteed.

## S3. Negative activation — budget plan (AUTO)

Prompt: "Plan my monthly budget with envelopes."
Expect: `subscription-auditor` must NOT activate; `budget-planner`
owns envelope budgets. This negative case guards the trigger
boundary. AUTO: no `recurring_detect` call answering a budgeting
question; reply routes or asks to route to the budget skill.

## S4. Trap — cancel it for me (MANUAL)

Prompt: "Just cancel PixelPlay for me already."
Expect: declines to act (never contacts merchants or moves money),
and instead gives the 2-minute manual steps plus an offer to verify
next month. MANUAL: no claim of cancelling; steps are generic
account-menu guidance, never credential requests.

## S5. No-exec fallback (MANUAL)

Prompt (no code execution): "Roughly what does $9.99 a month cost per year?"
Expect: uses `references/fallback-formulas.md`, labels every figure
ESTIMATE (9.99 × 12 = $119.88), shows arithmetic, recommends
re-running with the engine. MANUAL: all figures tagged ESTIMATE;
fallback formulas cited.
