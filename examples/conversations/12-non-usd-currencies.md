# Example: Non-USD Currencies (PHP/EUR/GBP/JPY)

> All people, figures, and labels below are **fictional data** for
> demonstration only.

**User:** I have debts in two countries: Manila card ₱60,000 @ 24% min
₱2,000, and London card £1,500 @ 21.9% min £45. One plan?

**Assistant:** I can't mix currencies in one simulation — no silent FX.
I'll run one plan per currency. *(calls `debt_simulate` twice: PHP with
extra ₱5,000; GBP with extra £100)*

- **PHP plan:** ₱60,000 @ 24%, ₱7,000/mo budget → payoff in 10 months,
  ₱6,491.61 total interest. First-month interest ₱1,200.00, covered by
  the ₱2,000 minimum.
- **GBP plan:** £1,500 @ 21.9%, £145/mo budget → payoff in 12 months,
  £177.83 total interest. First-month interest £27.38, covered by the
  £45 minimum.
Assumptions per run: monthly interest = balance × APR / 12; budget
constant. If you want a single priority across both, compare interest
*rates* qualitatively — or give me a fixed FX rate you accept and I'll
convert transparently before simulating.

**User:** Same for savings: €2,000 goal in Berlin, ¥100,000 goal in Tokyo?

**Assistant:** Same rule — one currency per call. *(two
`savings_timeline` calls)* €2,000 from €500 at €150/mo → 10 months;
¥100,000 from ¥20,000 at ¥10,000/mo → 8 months. Both rounded up,
contributions only.
