# Goal Ladder

A default priority order for `savings-planner` when the user has no
strong preference. Priorities are suggestions — the user's order wins.

1. Starter emergency buffer (1 month of essentials).
2. High-priority sinking funds (insurance excess, annual bills).
3. Covered emergency fund (3 months).
4. Named goals by date (trip, deposit, course).
5. Resilient emergency fund (6 months).
6. Unprioritized wishes (fund last, in listed order).

Rules of thumb:

- Minimums are promises: keep total minimums under the monthly pool
  or the engine reports `underfunded`.
- One goal per label; duplicate labels are rejected, so "Trip 2027"
  and "Trip 2028" stay distinct.
- Re-run `goals_allocate` whenever the pool changes — a raise or a
  bill reshuffles everything below the top priority.
