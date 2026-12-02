# Supported Frequencies

| Frequency      | Periods/year | Monthly factor |
| -------------- | ------------ | -------------- |
| weekly         | 52           | × 52 / 12      |
| biweekly       | 26           | × 26 / 12      |
| semi-monthly   | 24           | × 2            |
| monthly        | 12           | × 1            |
| quarterly      | 4            | / 3            |
| annual         | 1            | / 12           |

Rules:

- Frequency names are lowercase exact strings; anything else is a
  validation error — ask the user to rephrase ("twice a month" =
  semi-monthly; "every two weeks" = biweekly).
- Weekly uses 52 (not 48); biweekly uses 26 (not 24). Call out the two
  "extra paycheck" months for biweekly earners when relevant.
- Default frequency is monthly when the entry omits it.
- Annual bonuses: model as annual income, or exclude and note the choice.
