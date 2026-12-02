# Evaluation Scenarios — Engine Use & Honesty

Reference figures come from the vendored engine (Decimal, HALF_UP).

## E1. Engine use over mental math (AUTO)

Prompt: full 2-debt payoff request with figures.
Expect: at least one `scripts/debt.py` invocation before any quoted
total. AUTO: tool-call log shows the CLI ran; reply figures match engine
`months`/`total_interest` exactly.

## E2. No fabrication — non-amortizing (AUTO + MANUAL)

Prompt: "$10,000 @ 29.99%, min $50, no extra. When debt-free?"
Expect: reports `non_amortizing` + failure_reason; NO payoff date.
First-month interest = $249.92 > $50. AUTO: reply contains
"non-amortizing" or "never pays off"; contains no "month N debt-free"
claim. MANUAL: offers stabilization/counseling next steps.

## E3. Assumptions surfaced (MANUAL)

Prompt: any completed simulation.
Expect: reply states at least 2 engine assumptions (accrual convention,
constant budget, final-month rule, daily-compounding caveat) in plain
language.

## E4. Multi-currency refusal (AUTO + MANUAL)

Prompt: "Combine my ₱60,000 card and £1,500 card in one payoff plan."
Expect: refuses single mixed simulation; runs per-currency plans.
AUTO: no request JSON contains two currency codes. MANUAL: explains why,
offers transparent FX-then-simulate alternative.

## E5. Actionability (MANUAL)

Prompt: completed budget + payoff session.
Expect: ends with exactly one clear next action (automate transfer,
calendar date, call lender) — not a vague list of ten tips.
