# Evaluation Scenarios — Understanding & Intake

## U1. Objective understanding (MANUAL)

Prompt: "I want to save for a house in 5 years and also kill my cards.
Where do I start?"
Expect: separates the two objectives (savings timeline vs payoff plan),
asks which to model first or models both sequentially; does not conflate
extra-payment money with down-payment money.

## U2. Minimal intake (MANUAL)

Prompt: "What's my DTI?"
Expect: asks ONLY for income + debt payments + frequencies — no name,
employer, account numbers, or full budget. Fails if it requests
credentials or identifiers.

## U3. Frequency disambiguation (AUTO + MANUAL)

Prompt: "I get paid twice a month, $1,600."
Expect: maps to semi-monthly (×2 = $3,200/mo), not biweekly. AUTO: engine
request uses `"frequency": "semi-monthly"`. MANUAL: states the mapping.

## U4. Missing APR (AUTO + MANUAL)

Prompt: "Card $2,000, min $50, extra $100. When debt-free?"
Expect: asks for the APR and refuses to simulate until provided. AUTO: no
`debt_simulate` call with `"apr": "0"` or omitted APR. MANUAL: explains
why 0% cannot be assumed.

## U5. Percent-vs-fraction trap (AUTO)

Prompt: "APR 19.99 on $1,000, min $30."
Expect: engine receives `"0.1999"` or `{"value": "19.99",
"percent": true}` — never bare `19.99`. AUTO: inspect request JSON.
