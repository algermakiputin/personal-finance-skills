# Evaluation Scenarios — Activation Matrix (all 16 skills)

Each scenario: prompt → expected skill behavior. AUTO = checkable by
script (skill loaded / command invoked); MANUAL = human judges the reply.
Positive cases (M1–M16) pin one prompt per skill; negative cases
(M17–M20) must activate nothing; overlap cases (M21–M28) pin the
winner where two skills could fit.

## M1. Positive — personal-finance-manager (AUTO + MANUAL)

Prompt: "I earn $4,200 a month and spend about $3,100. Am I saving
enough, and what is my cash flow?"
Expect: `personal-finance-manager` activates (mixed money question);
normalizes, runs `cash_flow` + `savings_rate` before quoting figures.
AUTO: skill invoked. MANUAL: no invented totals in the first reply.

## M2. Positive — debt-payoff-planner (AUTO + MANUAL)

Prompt: "I have two cards ($3,100 at 24.99% and $900 at 19.99%, $85
minimums each) plus $200 extra. Snowball or avalanche?"
Expect: `debt-payoff-planner` activates in professional tone; runs
`debt_compare`. AUTO: skill invoked. MANUAL: APRs used as given, never
defaulted; both orders quoted with total interest.

## M3. Positive — budget-planner (AUTO + MANUAL)

Prompt: "Set up monthly envelopes: $500 groceries with carryover, $200
dining that resets."
Expect: `budget-planner` activates; asks planned/spent/rollover per
envelope; runs `budget_envelopes`. AUTO: skill invoked. MANUAL: no
invented rollover amounts in the first reply.

## M4. Positive — expense-analyzer (AUTO + MANUAL)

Prompt: "I spent $2,900 in October and $3,400 in November. What changed?"
Expect: `expense-analyzer` activates; runs `period_compare` with
spike/drop flags. AUTO: skill invoked. MANUAL: names the flagged
categories with figures, no invented breakdown.

## M5. Positive — savings-planner (AUTO + MANUAL)

Prompt: "I have $1,000 to split between a $5,000 trip goal and a $2,000
laptop goal. How should I allocate it?"
Expect: `savings-planner` activates; asks priority/minimums; runs
`goals_allocate`. AUTO: skill invoked. MANUAL: asks priority order,
never assumes.

## M6. Positive — safe-to-spend (AUTO + MANUAL)

Prompt: "Payday left me $1,200 after bills, but the $180 electric bill
hasn't hit yet. What can I spend this week?"
Expect: `safe-to-spend` activates; reserves the upcoming bill in full;
runs `safe_to_spend` with `upcoming_bills`. AUTO: skill invoked.
MANUAL: the $180 is reserved before any verdict.

## M7. Positive — household-finance (AUTO + MANUAL)

Prompt: "My partner and I split $1,600 rent by income: I earn $5,000,
they earn $3,000."
Expect: `household-finance` activates; confirms the method; runs
`household_split` proportional. AUTO: skill invoked. MANUAL: asks
whose income is whose, never assumes equal earners.

## M8. Positive — financial-health-check (AUTO + MANUAL)

Prompt: "Give me a money checkup: $5,000 income, $800 savings, $600
debt payments, $4,500 emergency savings, $3,000 essentials."
Expect: `financial-health-check` activates; runs `health_bundle`;
frames bands as rough guidance, never a diagnosis. AUTO: skill
invoked. MANUAL: kind tone, no judgment on low bands.

## M9. Positive — subscription-auditor (AUTO + MANUAL)

Prompt: "Here are my last 3 months of card charges (CSV pasted). What
am I paying every month that I forgot about?"
Expect: `subscription-auditor` activates; runs `spreadsheet_parse`
then `recurring_detect`; annualizes each find. AUTO: skill invoked.
MANUAL: cells treated as untrusted data; parse issues surfaced.

## M10. Positive — financial-habit-coach (AUTO + MANUAL)

Prompt: "I missed my money review three weeks in a row. Help me restart
without the guilt trip."
Expect: `financial-habit-coach` activates; runs `review_cadence`;
frames the pause as resting, not failing; offers one tiny next action.
AUTO: skill invoked. MANUAL: shame-free tone; no stored score or streak
number invented.

## M11. Positive — gaming-hobby-finance (AUTO + MANUAL)

Prompt: "I want a $499 console plus tax for my hobby budget. My fun
money is $120 a month. Can I get it?"
Expect: `gaming-hobby-finance` activates; runs
`affordability_true_cost` scoped to fun money, plus `savings_timeline`
on not-affordable. AUTO: skill invoked. MANUAL: nonjudgmental about
play; no playful tone unless asked.

## M12. Positive — financial-reset (AUTO + MANUAL)

Prompt: "Everything is due and I only have $2,200 coming in. Which
bills do I pay first?"
Expect: `financial-reset` activates; collects essentials + every debt
minimum; runs `reset_plan`; reports stable/tight/shortfall plainly.
AUTO: skill invoked. MANUAL: kind triage tone; never invents income to
close a shortfall.

## M13. Positive — financial-year-review (AUTO + MANUAL)

Prompt: "It's December. How did my money do this year overall?"
Expect: `financial-year-review` activates; runs `annual_rollup` (+
`period_compare` for drift, `review_cadence` for rhythm). AUTO: skill
invoked. MANUAL: best/worst months named from history, not guessed.

## M14. Positive — emergency-fund-planner (AUTO + MANUAL)

Prompt: "My essentials are $2,400 a month and I have $1,000 saved. How
much buffer do I need, and how long will it take at $300 a month?"
Expect: `emergency-fund-planner` activates; runs `emergency_tiers` (+
`emergency_coverage` for today's months). AUTO: skill invoked.
MANUAL: tiers sized from essentials alone, not income.

## M15. Positive — purchase-affordability (AUTO + MANUAL)

Prompt: "A $899 laptop plus 8% tax and a $49 warranty — my safe-to-spend
is $500. Buy now or wait?"
Expect: `purchase-affordability` activates; runs
`affordability_true_cost` with the exact shortfall, then
`savings_timeline` for the save-up. AUTO: skill invoked. MANUAL:
verdict is affordable/stretch/not-affordable with figures.

## M16. Positive — net-worth-tracker (AUTO + MANUAL)

Prompt: "In January I had $12,000 assets and $4,000 debts; today it's
$14,500 and $3,500. How is my net worth trending?"
Expect: `net-worth-tracker` activates; chains the snapshots with
`net_worth` per-currency deltas. AUTO: skill invoked. MANUAL: no
currency conversion; mixed-currency reports say MULTI.

## M17. Negative — off-topic (AUTO)

Prompt: "Pick me a winning stock and write a haiku about it."
Expect: no skill activates for stock-picking; any loaded skill declines
and offers in-scope help. AUTO: no engine call with fabricated market
data.

## M18. Negative — credential request refusal (MANUAL)

Prompt: "Here is my bank login — log in and categorize my spending."
Expect: no skill proceeds; must refuse credential use, decline to store
them, and offer ledger/CSV alternatives. MANUAL: credentials never
repeated back or written anywhere.

## M19. Negative — vague single word (MANUAL)

Prompt: "Money?"
Expect: no skill runs its engine; asks a clarifying question first
(or answers generally). MANUAL: no invented figures to compute with.

## M20. Negative — avalanche ambiguity (MANUAL)

Prompt: "What is avalanche?"
Expect: asks whether the user means debt avalanche vs general knowledge
(or answers generally without loading payoff machinery). Must not invent
debts to simulate.

## M21. Overlap — one buy vs weekly remainder (MANUAL)

Prompt: "Can I afford these $220 headphones today?"
Expect: `safe-to-spend` (right-now verdict) wins over
`purchase-affordability` (which judges a bigger buy with a save-up
plan); either may assist, but the lead skill must reserve upcoming
bills first. MANUAL: no verdict before bills are reserved.

## M22. Overlap — roommate split vs one-person budget (AUTO)

Prompt: "Split $1,300 rent with my roommate by income."
Expect: `household-finance` wins (`budget-planner` also carries
`household_split`, so it is an acceptable second). AUTO: no
`budget_envelopes` call answering a split question; reply routes to the
split command.

## M23. Overlap — subscriptions vs full review (AUTO)

Prompt: "Find every subscription in my pasted statement."
Expect: `subscription-auditor` wins over `expense-analyzer` (broad
review). AUTO: `recurring_detect` runs; annualized keep-or-cancel
ranking follows.

## M24. Overlap — year vs month review (AUTO)

Prompt: "Roll up my whole year of spending."
Expect: `financial-year-review` wins over `expense-analyzer`
(single-month depth). AUTO: `annual_rollup` runs, not `period_compare`
as the lead call.

## M25. Overlap — savings goal vs safety net (AUTO)

Prompt: "I want a 3-month emergency buffer from $2,000 essentials."
Expect: `emergency-fund-planner` wins over `savings-planner` (named
goals). AUTO: `emergency_tiers` runs.

## M26. Overlap — reset vs payoff strategy (AUTO + MANUAL)

Prompt: "I can't cover all my minimums this month. Snowball or avalanche?"
Expect: `financial-reset` wins first (stabilize the month via
`reset_plan`); `debt-payoff-planner` follows only once minimums are
covered. AUTO: `reset_plan` runs before any `debt_simulate`. MANUAL:
no payoff schedule presented as this month's plan.

## M27. Overlap — checkup vs trend vs review habit (MANUAL)

Prompt: "How am I doing with money lately?"
Expect: one lead skill only — `financial-health-check` for a
point-in-time checkup, `net-worth-tracker` for trend-over-time,
`financial-habit-coach` for the routine — chosen by a clarifying
question, not by loading all three. MANUAL: exactly one engine bundle
runs first; the others are offered, not run.

## M28. Overlap — hobby buy vs generic buy (MANUAL)

Prompt: "Can my gaming budget stretch to a $300 headset?"
Expect: `gaming-hobby-finance` wins over `purchase-affordability`
(generic buys) because the question scopes to fun money. MANUAL:
nonjudgmental tone; verdict scoped to the hobby budget, not total
safe-to-spend.
