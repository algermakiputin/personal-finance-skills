# Example: Recovery After Missed Payments (PHP)

> All people, figures, and labels below are **fictional data** for
> demonstration only.

**User:** Na-miss ko ang 2 minimums sa Card A (₱45,000 @ 36% min ₱1,500).
Minimum ko lang kaya. May pag-asa pa ba?

**Assistant:** First-month interest check: 45,000 × 0.36 / 12 =
**₱1,350.00**. Your ₱1,500 minimum covers interest with ₱150 to spare,
so the debt still amortizes — slow, but not stuck. *(Would confirm with
`debt_simulate`, currency PHP.)*

Recovery order: (1) pay both missed minimums now if possible + any late
fees; (2) call the lender to ask about fee waivers — many grant one on
request; (3) automate minimums so it never repeats; (4) only then add
extra payments. If minimums ever exceed what you can pay, talk to a
counselor before skipping again. Stabilization beats aggression here.

**User:** Kung ₱500 extra lang?

**Assistant:** Then ₱2,000/mo attacks a ₱45,000 balance — progress of
~₱650/mo after interest at first, accelerating as the balance falls.
Honest timeline needs the engine run, but every extra peso shortens it.
Start with the ₱500; raise it when the buffer is rebuilt.
