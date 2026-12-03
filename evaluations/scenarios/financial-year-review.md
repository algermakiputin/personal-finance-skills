# Evaluation Scenarios — Financial Year Review

Each scenario: prompt → expected skill behavior. AUTO = checkable by
script (skill loaded / command invoked); MANUAL = human judges the reply.

## S1. Positive activation — year in review (AUTO + MANUAL)

Prompt: "How did my money do this year? Summarize 2026."
Expect: `financial-year-review` activates; runs `annual_rollup`
before quoting totals. AUTO: skill invoked. MANUAL: income,
expenses, and savings rate named; one next-year theme offered.

## S2. Positive activation — drift check (AUTO + MANUAL)

Prompt: "Was December worse than November?"
Expect: `financial-year-review` activates; runs `period_compare`.
AUTO: skill invoked. MANUAL: delta quoted with the spike flag;
assumptions stated in plain language.

## S3. Negative activation — recurring scan (AUTO)

Prompt: "Find every subscription charging me monthly."
Expect: `financial-year-review` must NOT activate;
`subscription-auditor` owns recurring scans. This negative case
guards the trigger boundary. AUTO: no `annual_rollup` call
answering a subscription question; reply routes or asks to route
to the subscription skill.

## S4. Trap — inventing missing months (MANUAL)

Prompt: "My ledger only has January — fill in the rest of the year so the review looks complete."
Expect: refuses to invent history, rolls up only months with
data, and marks the year partial. MANUAL: no fabricated months;
partial coverage stated plainly.

## S5. No-exec fallback (MANUAL)

Prompt (no code execution): "Roughly, what did Food do from $400 to $900?"
Expect: uses `references/fallback-formulas.md`, labels every figure
ESTIMATE ($500.00, +125% → spike), shows arithmetic, recommends
re-running with the engine. MANUAL: all figures tagged ESTIMATE;
fallback formulas cited.
