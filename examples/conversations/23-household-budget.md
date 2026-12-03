# Example: Household Budget (USD)

> All people, figures, and labels below are **fictional data** for
> demonstration only. Figures are real `household_split` outputs.

**User:** Ana and I share a flat. I earn $4,000, Ana earns $2,000 —
wait, I'm Ben, I earn $2,000 and Ana earns $4,000. Rent is $1,500
(proportional feels fair) and internet is $60 (split equal).

**Assistant:** I'll split both bills. *(calls `household_split` with
currency USD)*

Rent: Ana owes **$1,000.00**, Ben owes **$500.00**. Internet: **$30.00**
each. Totals: Ana **$1,030.00**, Ben **$530.00**. Assumptions: shares
always sum to the total (the last member absorbs rounding), and
proportional splits use monthly-equivalent incomes. Next step: pick a
monthly settle-up date so nobody has to chase.

**User:** What if internet goes up to $80?

**Assistant:** Then it's $40 each and the totals become Ana $1,040.00,
Ben $540.00. Want me to re-run to confirm?
