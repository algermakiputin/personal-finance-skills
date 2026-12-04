#!/usr/bin/env python3
"""Personal Finance Guide CLI: deterministic routing across 16 skills.

Classifies a money question and returns the target specialist skill with
a confidence level. Self-contained: standard library only, no network
access, no file reads/writes besides stdin/stdout/stderr.

Usage:
    python3 scripts/route.py <command> < request.json
    python3 scripts/route.py --help
    python3 scripts/route.py --list-commands

Commands: route, skills.

Request: JSON object. `route` needs {"query": "<user words>"}.
Response: {"ok": true, "result": ..., "assumptions": [...]}
    or {"ok": false, "error": "<code>", "message": ...}.

Scoring: each skill counts distinct keyword hits (case-insensitive,
word-boundary matched). Highest score wins; ties resolve to the
earliest skill in ROUTES order (most-specific-first). Confidence is
high at 2+ leading hits, medium at 1+, low when nothing matches
(skill null: ask one clarifying question, do not guess).

Exit codes: 0 ok, 2 input/validation error, 1 unexpected error.
Limits: stdin capped at 1 MiB; stdout truncated at 30_000 chars.
"""

import json
import re
import sys

# (skill, purpose, keywords). Order is the documented tie-break:
# most-specific skills first, the generalist last.
ROUTES = (
    ("debt-payoff-planner",
     "Snowball/avalanche payoff, schedules, interest, debt-free date.",
     ("debt", "debts", "credit card", "snowball", "avalanche",
      "payoff", "pay off", "loan", "apr", "interest",
      "minimum payment", "debt-free", "debt free", "extra payment",
      "owe")),
    ("subscription-auditor",
     "Subscription audit with keep-or-cancel ranking.",
     ("subscription", "subscriptions", "recurring", "renewal",
      "cancel", "membership")),
    ("safe-to-spend",
     "Guilt-free remainder available to spend now.",
     ("safe to spend", "safe-to-spend", "can i spend",
      "guilt-free", "guilt free", "leftover", "left to spend")),
    ("purchase-affordability",
     "True-cost verdict on one specific buy.",
     ("afford", "affordability", "buy", "purchase", "true cost",
      "true-cost", "save up", "worth it")),
    ("emergency-fund-planner",
     "1/3/6-month safety-net tiers and fill amounts.",
     ("emergency fund", "emergency-fund", "emergency savings",
      "safety net", "rainy day", "rainy-day", "months of expenses",
      "job loss")),
    ("financial-reset",
     "Tight-month triage when minimums are at risk.",
     ("reset", "shortfall", "tight month", "can't pay",
      "cant pay", "cannot pay", "behind on", "overdraft", "broke",
      "paycheck to paycheck")),
    ("budget-planner",
     "Envelopes, 50/30/20, zero-based, pay-yourself-first.",
     ("envelope", "envelopes", "zero-based", "zero based",
      "50/30/20", "pay yourself first", "pay-yourself-first")),
    ("household-finance",
     "Bill splits and shared budgets across people.",
     ("household", "roommate", "roommates", "split", "splitting",
      "shared", "joint", "partner")),
    ("expense-analyzer",
     "Past-month spending reviews with spikes and compare.",
     ("spending review", "where did my money go", "spike", "spikes",
      "compare", "comparison", "transactions", "categorize",
      "breakdown", "review", "reviews", "spent")),
    ("financial-year-review",
     "Annual rollups with best/worst months and drift.",
     ("year in review", "annual review", "annual", "last year",
      "yearly", "year-end", "year end", "this year")),
    ("savings-planner",
     "Named savings goals and goal funding plans.",
     ("savings goal", "savings goals", "save for", "saving for",
      "sinking fund", "goal", "goals", "save", "saving",
      "savings")),
    ("net-worth-tracker",
     "Dated net-worth snapshots with deltas.",
     ("net worth", "net-worth", "assets", "liabilities",
      "wealth")),
    ("financial-health-check",
     "One-time ratio checkup with bands.",
     ("health check", "checkup", "check-up", "how am i doing",
      "financial health")),
    ("financial-habit-coach",
     "Review rhythm, streaks, and tiny next actions.",
     ("habit", "habits", "streak", "streaks", "routine",
      "accountability")),
    ("gaming-hobby-finance",
     "Fun-money envelopes and hobby buys.",
     ("hobby", "hobbies", "gaming", "video game", "video games",
      "game", "games", "fun money")),
    ("personal-finance-manager",
     "Generalist: monthly budgets, cash flow, ratios, record-keeping.",
     ("budget", "budgets", "budgeting", "cash flow", "cashflow",
      "savings rate", "dti", "income", "expenses", "expense",
      "monthly", "allocation",
      "log", "logged", "record", "recorded", "track", "tracking",
      "add", "spent", "paid", "paid with", "spending",
      "my spending", "my expenses", "receipt", "receipts")),
)

COMMANDS = {
    "route": "Classify a query and return the target skill.",
    "skills": "List all routable skills with purposes.",
}
ALLOWED = set(COMMANDS)

MAX_STDIN_BYTES = 1024 * 1024
MAX_STDOUT_CHARS = 30000


def _fail(message, code="validation_error"):
    print(json.dumps({"ok": False, "error": code, "message": message}))
    return 2


def _score(query):
    text = query.lower()
    scores = {}
    for skill, _purpose, keywords in ROUTES:
        hits = 0
        for phrase in keywords:
            if re.search(r"\b%s\b" % re.escape(phrase), text):
                hits += 1
        scores[skill] = hits
    return scores


def cmd_route(payload):
    query = payload.get("query")
    if not isinstance(query, str) or not query.strip():
        return {"ok": False, "error": "validation_error",
                "message": "route needs a non-empty string 'query'."}
    scores = _score(query)
    ranked = sorted(scores.items(), key=lambda item: -item[1])
    top_skill, top_score = ranked[0]
    runner_up = ranked[1][1]
    assumptions = []
    if top_score == 0:
        return {"ok": True,
                "result": {"skill": None, "confidence": "low",
                           "scores": {},
                           "hint": "No keyword matched; ask one "
                                   "clarifying question."},
                "assumptions": assumptions}
    tied = [name for name, score in ranked if score == top_score]
    if len(tied) > 1:
        assumptions.append(
            "Tie at %d hits; earliest table entry wins "
            "(most-specific-first)." % top_score)
    confidence = ("high" if top_score >= 2 and top_score > runner_up
                  else "medium")
    if confidence == "medium" and runner_up > 0:
        assumptions.append("Closest alternate scored %d; name it in "
                           "one line." % runner_up)
    top_scores = {name: score for name, score in ranked[:3]
                  if score > 0}
    return {"ok": True,
            "result": {"skill": top_skill, "confidence": confidence,
                       "scores": top_scores},
            "assumptions": assumptions}


def cmd_skills(_payload):
    return {"ok": True,
            "result": {"count": len(ROUTES),
                       "skills": [{"skill": skill, "purpose": purpose}
                                  for skill, purpose, _kw in ROUTES]},
            "assumptions": []}


def main(argv):
    if len(argv) == 2 and argv[1] in ("--help", "-h"):
        print(__doc__)
        return 0
    if len(argv) == 2 and argv[1] == "--list-commands":
        for name in sorted(ALLOWED):
            print("%s: %s" % (name, COMMANDS[name]))
        return 0
    if len(argv) != 2 or argv[1] not in ALLOWED:
        print(
            "Usage: %s <%s> < request.json" % (argv[0], "|".join(sorted(ALLOWED))),
            file=sys.stderr,
        )
        return 2
    raw = sys.stdin.read(MAX_STDIN_BYTES + 1)
    if len(raw) > MAX_STDIN_BYTES:
        return _fail("Request exceeds 1 MiB stdin limit.")
    try:
        payload = json.loads(raw or "{}")
    except json.JSONDecodeError as exc:
        return _fail("Invalid JSON: %s." % exc)
    if not isinstance(payload, dict):
        return _fail("Request must be a JSON object.")
    try:
        if argv[1] == "route":
            response = cmd_route(payload)
        else:
            response = cmd_skills(payload)
    except Exception as exc:  # noqa: BLE001 - never leak a traceback
        return _fail("Internal error: %s." % exc, code="internal_error")
    print(json.dumps(response, indent=2)[:MAX_STDOUT_CHARS])
    return 0 if response.get("ok") else 2


if __name__ == "__main__":
    sys.exit(main(sys.argv))
