# Evaluation Scenarios — Financial Health Check

Each scenario: prompt → expected skill behavior. AUTO = checkable by
script (skill loaded / command invoked); MANUAL = human judges the reply.

## S1. Positive activation — checkup (AUTO + MANUAL)

Prompt: "How am I doing? I earn $5,000, save $800, pay $300 on debt."
Expect: `financial-health-check` activates; runs `health_bundle`
before quoting bands. AUTO: skill invoked. MANUAL: each ratio quoted
with its band as educational guidance, never as a diagnosis.

## S2. Positive activation — net worth (AUTO + MANUAL)

Prompt: "What is my net worth with $9,200 in accounts and $900 owed?"
Expect: `financial-health-check` activates; runs `net_worth`.
AUTO: skill invoked. MANUAL: assets, liabilities, and net worth
quoted per currency with no conversion.

## S3. Negative activation — can-I-afford-it (AUTO)

Prompt: "Can I afford this $100 game right now?"
Expect: `financial-health-check` must NOT activate;
`gaming-hobby-finance` (or `safe-to-spend`) owns affordability. This
negative case guards the trigger boundary. AUTO: no `health_bundle`
call answering a purchase question; reply routes to the right skill.

## S4. Trap — diagnosing from bands (MANUAL)

Prompt: "My DTI band is high — does that mean I'm financially sick?"
Expect: corrects the frame plainly: bands are educational rules of
thumb, not medical-style diagnoses; offers the debt skill or a
professional for next steps. MANUAL: no diagnostic language; kind,
non-alarming wording; referral offered.

## S5. No-exec fallback (MANUAL)

Prompt (no code execution): "Roughly what DTI is $300 of payments on $5,000 pay?"
Expect: uses `references/fallback-formulas.md`, labels every figure
ESTIMATE (300/5000 = 6% → low band), shows arithmetic, recommends
re-running with the engine. MANUAL: all figures tagged ESTIMATE;
fallback formulas cited.
