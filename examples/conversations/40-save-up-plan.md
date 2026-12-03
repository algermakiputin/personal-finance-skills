# Example: Save-Up Plan (USD)

> All people, figures, and labels below are **fictional data** for
> demonstration only. Figures are real `savings_timeline` outputs.

**User:** The laptop costs $989.92 all-in. I have $200 saved and can
set aside $150 a month. How long?

**Assistant:** I'll run the timeline. *(calls `savings_timeline`)*

**6 months** at $150.00/month from $200.00 saved. Assumptions: no
interest growth; months rounded up. Next step: move the first
$150.00 today so month one starts now.

**User:** What if I find it refurbished for $700 all-in?

**Assistant:** Then the goal drops to $700.00 — **4 months** at
the same pace. *(re-ran `savings_timeline`)* Tell me the real
refurbished quote and I'll lock it in exactly.
