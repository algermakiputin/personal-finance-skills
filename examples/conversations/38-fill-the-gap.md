# Example: Fill-the-Gap Pace (USD)

> All people, figures, and labels below are **fictional data** for
> demonstration only. Figures are real `emergency_coverage` and
> `savings_timeline` outputs.

**User:** Same buffer — $1,200 saved on $2,500 essentials. How many
months am I covered, and how long to the full $15,000 at $300?

**Assistant:** I'll check coverage and the timeline. *(calls
`emergency_coverage`, then `savings_timeline`)*

Coverage today is **0.48 months** — about two weeks. The full
$15,000.00 from $1,200.00 at $300.00/month takes **46 months**.
Assumptions: coverage is savings over monthly essentials; no
interest growth; months rounded up.

**User:** Can I speed that up?

**Assistant:** Bumping to $400.00/month cuts it to **35 months**.
*(re-ran `savings_timeline`)* — say the word and I'll lock in the
new pace.
