# Contributing

Thanks for helping improve Personal Finance Skills.

## Ground rules

- All financial math lives in `packages/finance-core` and must use
  `Decimal` — never float — with the shared rounding config.
- Python standard library only for the engine (no third-party deps).
- Every engine change needs unit tests under `tests/`.
- Run `python3 -m unittest discover -s tests` before opening a PR.
- Never commit real financial data, credentials, or personal information.
  Use the synthetic fixtures in `examples/datasets/`.
- Follow the existing JSON schemas; bump `CHANGELOG.md` for any
  user-visible change.

## Workflow

1. Fork and create a feature branch.
2. Make the smallest change that fixes the problem.
3. Add or update tests and docs.
4. Open a PR describing the behavior change and verification steps.

## Code of conduct

By participating you agree to the [Code of Conduct](CODE_OF_CONDUCT.md).
