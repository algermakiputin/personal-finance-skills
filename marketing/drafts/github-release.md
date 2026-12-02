# Draft: GitHub Release Notes (v1.1.0)

## Personal Finance Skills v1.1.0

Two free, MIT-licensed agent skills with a deterministic Python engine —
the model explains, the engine computes.

**Skills**

- `personal-finance-manager` — budgets, cash flow, savings rate, DTI,
  emergency coverage, safe-to-spend, savings timelines
- `debt-payoff-planner` — snowball vs avalanche, interest accrual,
  payoff schedules, honest non-amortizing verdicts

**In this release**

- Stdlib-only engine (zero dependencies), vendored into each skill
- 8 CSV templates + guides, 12 worked conversations, 5 eval scenarios
- Prompt kits for chat surfaces without Skills support
- Per-platform install guides (Claude Code, claude.ai, Codex, Cursor,
  Copilot, ChatGPT, APIs)
- Reproducible builds: `sha256sum -c SHA256SUMS`

**Verify**

```bash
# download all 8 files, then:
sha256sum -c SHA256SUMS
```

Full changelog: CHANGELOG.md. Educational tooling, not financial advice.
