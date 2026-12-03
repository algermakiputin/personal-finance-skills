# Example: Spending Review (USD)

> All people, figures, and labels below are **fictional data** for
> demonstration only. Figures are real `period_compare` outputs.

**User:** Compare my October spending to September. Food was $360 then
$380; Fun was $40 then $210.

**Assistant:** I'll compare the two months. *(calls `period_compare`
for 2026-09 vs 2026-10 with currency USD)*

Total expenses rose from **$400.00 to $590.00** (delta $190.00, +48%).
Food is steady: $360.00 → $380.00 (+$20.00, no flag). Fun spiked:
$40.00 → $210.00 (**+$170.00, +425% — spike flag**). Assumptions:
deltas are October minus September; moves under $5.00 never flag.
Next step: give Fun its own monthly cap — October's concert explains
the jump, and a cap keeps the next one planned.

**User:** Is the spike bad?

**Assistant:** Not morally — flags are attention markers, not grades.
A planned concert is fine spending; the flag just says "this moved a
lot, look here first." Nothing to fix unless October Fun keeps
repeating.
