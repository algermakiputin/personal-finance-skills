# Routing Table — Activation Matrix

Full per-skill playbooks for the guide. Each entry: what triggers the
route, the condensed steps to guide the user right now, the engine
commands the specialist would run, the templates involved, and when to
ask the user to install the full specialist skill.

Conventions shared by every route: one currency per analysis (refuse
to mix), amounts as decimal strings, never mental arithmetic for exact
figures — guide-direct figures are ESTIMATES (see
`fallback-formulas.md`); exact math needs the specialist skill.

## personal-finance-manager (generalist)

- Triggers: monthly budget, cash flow, income vs expenses, savings
  rate, DTI, "how is my budget", mixed money questions.
- Playbook: 1. Intake income + expense rows (label, amount,
  frequency). 2. Normalize to monthly. 3. Report cash flow
  (income − expenses), savings rate, DTI band. 4. Suggest one
  allocation tweak.
- Engine commands: `normalize`, `cash_flow`, `savings_rate`, `dti`,
  `budget_allocation`.
- Templates: `budget/`, `savings/`, `financial-review/`.
- Escalate when the user wants saved scenarios, repeat runs, or the
  full command set — install the specialist skill.
- Record-keeping (log/add/track spending): 1. Confirm the parsed
  entry back (amount, what, account/"paid with", date, currency —
  ask for whichever is missing; never invent the account).
  2. Save FIRST: name the specialist install
  (`personal-finance-manager`, `ledger_add_expense`) for the ledger
  save, or — with no workspace/code execution — keep the confirmed
  entry in chat with ready-to-save details. 3. Only then, as an
  optional second step, mention a Hunter Vault connection can also
  hold the entry. Never reverse this order: Vault is never the
  first or only save option, and an entry is never "unsaved" just
  because Vault is not connected.

## debt-payoff-planner

- Triggers: debt, credit cards, loans, snowball, avalanche, payoff,
  APR, interest, minimum payments, debt-free date, extra payments.
- Playbook: 1. Intake per debt: label, balance, APR, minimum, extra
  available. Never assume a missing APR is 0 — ask. 2. Explain
  snowball (smallest balance first) vs avalanche (highest APR first).
  3. Give payoff order and which strategy wins on interest. 4. If a
  payment looks non-amortizing, say so plainly.
- Engine commands: `debt_simulate`, `debt_compare`.
- Templates: `debt/`.
- Escalate for month-by-month schedules, exact interest totals, and
  promo/variable APR modeling.

## budget-planner

- Triggers: envelopes, envelope budget, 50/30/20, zero-based,
  pay-yourself-first, budget categories.
- Playbook: 1. Pick a system (envelopes for control, 50/30/20 for
  simplicity, zero-based for tight months). 2. Assign every unit of
  income a job. 3. State rollover rules for unspent envelopes.
  4. Flag any category over its envelope.
- Engine commands: `budget_envelopes`.
- Templates: `budget-planner/`.
- Escalate for multi-envelope rollover tracking across months.

## expense-analyzer

- Triggers: spending review, "where did my money go", month
  compare, spikes, category breakdown, transaction review.
- Playbook: 1. Intake two periods of categorized spending (or one
  for a snapshot). 2. Compare totals and per-category deltas.
  3. Flag spikes/drops over ~20% with a one-line hypothesis each.
  4. Name the top 3 categories to watch.
- Engine commands: period compare, recurring detection, rollups.
- Templates: `expense-analyzer/`.
- Escalate for automated recurring-charge scans and annual rollups.
- Not this route for subscriptions specifically — see
  `subscription-auditor`.

## savings-planner

- Triggers: savings goal, save for X, sinking fund, goal funding.
- Playbook: 1. Intake goals: label, target, deadline, saved so far.
  2. Compute monthly funding per goal (target − saved ÷ months).
  3. Rank by deadline urgency. 4. State the total monthly savings
  bill and whether cash flow covers it.
- Engine commands: `goals_allocate`, `savings_timeline`.
- Templates: `savings-planner/`.
- Escalate for multi-goal optimization and timeline simulations.
- Not this route for safety-net tiers — see
  `emergency-fund-planner`.

## safe-to-spend

- Triggers: "can I spend", safe to spend, guilt-free remainder,
  "what is left", leftover money.
- Playbook: 1. Intake income to date, committed bills, and savings
  transfers. 2. Remainder = income − bills − savings. 3. Give the
  verdict as a single number plus the buffer kept back. 4. Never
  count unarrived income.
- Engine commands: safe-to-spend remainder.
- Templates: `safe-to-spend/`.
- Escalate for bill-aware tracking across paydays.
- Not this route for judging one specific buy — see
  `purchase-affordability`.

## household-finance

- Triggers: household, roommate, split bills, shared costs, joint
  budget, partner money.
- Playbook: 1. Intake members, shared bills, and the split rule
  (equal, proportional to income, shares, custom). 2. Compute
  per-member totals. 3. State who owes whom for settlement.
  4. Confirm the rule before finalizing — never assume equal.
- Engine commands: `household_split`.
- Templates: `household-finance/`.
- Escalate for joint envelopes and multi-month shared tracking.

## financial-health-check

- Triggers: health check, checkup, "how am I doing", money ratios,
  financial health.
- Playbook: 1. Intake income, debts + minimums, expenses, savings
  balance. 2. Report the three bands: savings rate, DTI,
  emergency coverage in months. 3. Give one verdict line plus the
  single weakest band to fix first.
- Engine commands: `health_bundle`.
- Templates: `financial-health-check/`.
- Escalate for tracked checkups over time.

## subscription-auditor

- Triggers: subscription, subscriptions, recurring charges,
  renewals, cancel or keep, memberships.
- Playbook: 1. Intake recurring items: label, amount, frequency,
  renewal date. 2. Annualize everything (monthly × 12). 3. Rank
  keep-or-cancel by cost vs stated use. 4. List upcoming renewals
  in calendar order.
- Engine commands: recurring detection, annualization.
- Templates: `subscription-auditor/`.
- Escalate for statement-scan detection and renewal calendars.

## financial-habit-coach

- Triggers: habits, streaks, routine, accountability, review
  rhythm, "stay on track".
- Playbook: 1. Intake the current review habit (or none).
  2. Compare this period vs last in one table. 3. Name the streak
  (or start one). 4. Assign exactly one tiny next action.
- Engine commands: period deltas, streaks-from-history.
- Templates: `financial-habit-coach/`.
- Escalate for tracked streaks and scheduled review rhythms.

## gaming-hobby-finance

- Triggers: hobby, gaming, video games, fun money, collectibles,
  hobby buys.
- Playbook: 1. Set a fun-money envelope that never touches bills
  or savings. 2. True-cost check the buy (price + fees + upkeep).
  3. If short, give the save-up timeline. 4. Keep it guilt-free
  inside the envelope.
- Engine commands: true-cost checks, save-up timelines.
- Templates: `gaming-hobby-finance/`.
- Escalate for tracked hobby envelopes across months.

## financial-reset

- Triggers: broke, shortfall, tight month, can't pay, behind on
  bills, overdraft, reset, paycheck to paycheck.
- Playbook: 1. Minimums first: cover every minimum payment before
  anything else. 2. Triage verdict: stable, tight, or shortfall.
  3. Stop new debt; protect a tiny buffer. 4. Only then discuss
  extra payments or goals.
- Engine commands: `reset_plan`.
- Templates: `financial-reset/`.
- Escalate for 30-day tracked triage plans.
- This route takes precedence over payoff strategy whenever
  minimums are at risk.

## financial-year-review

- Triggers: year in review, annual review, last year, yearly
  summary, year-end.
- Playbook: 1. Intake monthly totals (or as many months as exist).
  2. Name best and worst months with one-line causes. 3. Report
  full-year income, spending, savings rate. 4. Flag drift vs the
  prior year or plan.
- Engine commands: annual rollups, drift checks.
- Templates: `financial-year-review/`.
- Escalate for tracked multi-year comparisons.

## emergency-fund-planner

- Triggers: emergency fund, safety net, rainy-day fund, months of
  expenses, job-loss buffer.
- Playbook: 1. Intake monthly essentials and current fund balance.
  2. Targets: 1/3/6 months of essentials. 3. Report coverage in
  months plus the gap to the next tier. 4. Give the monthly fill
  amount to reach it.
- Engine commands: `emergency_tiers`, `emergency_coverage`.
- Templates: `emergency-fund-planner/`.
- Escalate for tier-fill timelines and tracked coverage.

## purchase-affordability

- Triggers: afford, buy, purchase, "should I buy", true cost,
  save up for, worth it.
- Playbook: 1. Intake price + fees + upkeep (true cost), cash
  available, and savings impact. 2. Verdict: afford now, save up
  (with timeline), or skip. 3. Never approve a buy that breaks
  minimums or the emergency tier. 4. State the shortfall plainly
  when it fails.
- Engine commands: `affordability_true_cost`.
- Templates: `purchase-affordability/`.
- Escalate for tracked save-up plans.
- Not this route for "what can I spend right now" — see
  `safe-to-spend`.

## net-worth-tracker

- Triggers: net worth, assets, liabilities, wealth trend, "what
  am I worth".
- Playbook: 1. Intake dated assets and liabilities (one list
  each). 2. Net worth = assets − liabilities, per currency.
  3. Compare vs the prior snapshot: delta and drift flags.
  4. Never mix currencies in one total.
- Engine commands: snapshots, per-currency deltas.
- Templates: `net-worth-tracker/`.
- Escalate for tracked snapshot history and drift alerts.
