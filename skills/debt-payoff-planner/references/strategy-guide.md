# Snowball vs Avalanche

## Definitions

- **Snowball:** pay minimums everywhere; all extra goes to the smallest
  balance. Order: starting balance ascending, fixed for the run.
- **Avalanche:** pay minimums everywhere; all extra goes to the highest
  APR. Order: APR descending (balance breaks ties), fixed for the run.

Both hold `monthly_budget = Σ minimums + extra` constant and roll freed
minimums into the priority target.

## Trade-offs

|                        | Snowball              | Avalanche              |
| ---------------------- | --------------------- | ---------------------- |
| Total interest         | Usually higher        | Usually lowest         |
| First payoff           | Usually fastest       | Can be slow            |
| Motivation             | Quick wins            | Math-optimal progress  |
| Best when              | Needs momentum        | Wants minimum cost     |

## Guidance script

1. Run `debt_compare` and quote both totals honestly.
2. If the interest gap is small (< ~5%), say snowball's momentum may be
   worth it. If large, say avalanche saves real money.
3. If the user has missed payments or negative cash flow, pause the
   comparison: stabilization first (cover minimums, stop new borrowing).
4. Never shame either choice; both beat minimums-only.
