# Example: Emergency Fund (EUR)

> All people, figures, and labels below are **fictional data** for
> demonstration only.

**User:** I have €5,000 saved. Monthly essentials: rent €950, food €380,
transport €120, utilities €150, insurance €100/quarter. How many months
am I covered?

**Assistant:** *(calls `emergency_coverage`, currency EUR)*

Monthly essentials = 950 + 380 + 120 + 150 + (100/3) = **€1,633.33**.
Coverage = 5,000 / 1,633.33 = **3.06 months**. You're at the low end of
the common 3–6 month guidance. Assumptions: quarterly premium spread
evenly; "essentials" only, no wants. Next step: target 4 months
(€6,533.32) — €1,533.32 to go.

**User:** How long if I add €200/month?

**Assistant:** *(calls `savings_timeline`: goal €6,533.32, current
€5,000, €200/mo)* Remaining €1,533.32 / €200 = 7.67 → **8 months**
(rounded up, contributions only, no interest assumed).
