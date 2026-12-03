# Split Methods

A default guide for `household-finance` when the household has no
strong preference. The household's agreement wins — this only starts
the conversation.

1. **Equal** — same share each. Best for roommates sharing space
   evenly, or couples pooling everything.
2. **Proportional** — weighted by income. Best when incomes differ a
   lot and big bills (rent) should scale with pay.
3. **Shares** — weighted by an explicit list. Best for uneven rooms
   (3/2/1 for large/medium/small) or usage differences.
4. **Custom** — exact agreed amounts. Best for one-off deals ("I'll
   cover power if you cover internet").

Rules of thumb:

- Mixing methods per expense is normal: rent proportional, internet
  equal is a classic pairing.
- Proportional needs every member's monthly-equivalent income —
  convert annual figures first.
- Custom amounts must sum exactly to the expense; the engine rejects
  anything else.
- Re-run `household_split` whenever members or bills change — a new
  roommate reshuffles everything.
