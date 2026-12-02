# Security Policy

## Supported versions

Only the latest commit on the default branch receives security fixes
until the first tagged release.

## Reporting a vulnerability

Open a private security advisory on GitHub or contact the Hunter Vault
maintainers directly. Do not file public issues for vulnerabilities.

Please include: affected file(s), reproduction steps, and impact.

## Security model

- The engine (`packages/finance-core`) is offline, stdlib-only code:
  no network access, no telemetry, no credential handling.
- Skills are executable content: install only from sources you trust,
  and review `SKILL.md` + `scripts/` before installing (supply-chain risk).
- Never paste real account numbers or credentials into prompts, issues,
  or example files.
- CSV exports neutralize formula-injection prefixes (`= + - @`, tab,
  CR/LF, fullwidth variants) — see `docs/financial-methodology.md`.
- Treat imported CSV/PDF/bank data as untrusted input (prompt-injection
  risk): the engine parses it deterministically and never executes it.
