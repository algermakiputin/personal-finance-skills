# Privacy

Personal Finance Skills processes your financial data locally.

- **Local-first.** The `finance-core` engine runs on your machine (or in
  your agent's sandbox). It makes no network calls and sends no telemetry.
- **No accounts.** This repository provides code and skill definitions only;
  there is no hosted service and no data collection by Hunter Vault.
- **Agent platforms differ.** When a skill runs inside Claude, ChatGPT,
  Copilot, or similar, that platform's data policies apply to the
  conversation. Prefer anonymized or synthetic figures when experimenting.
- **Examples are synthetic.** All files under `examples/` use invented
  data. Do not commit real statements, account numbers, or credentials.
- **Exports.** Generated CSV/report files live wherever you save them;
  treat them as sensitive and delete or encrypt them when done.
