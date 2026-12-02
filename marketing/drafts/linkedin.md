# Draft: LinkedIn

AI assistants give confident money answers with occasionally wrong
arithmetic — and you can't tell by reading them.

I just open-sourced a fix I use myself: two Agent Skills (budgeting +
debt payoff, MIT) with a deterministic engine behind them. The model
handles conversation; tested Python handles every number — cash flow,
DTI, snowball vs avalanche schedules — and prints its assumptions with
each result. Edge cases get honest verdicts: a payment below monthly
interest returns "non-amortizing", never a fabricated payoff date.

Engineering notes for the curious: stdlib-only, zero dependencies,
offline; skills vendor the engine so each installs standalone;
reproducible ZIP builds with SHA-256 manifests; 144 tests; per-platform
install guides for Claude Code, Codex, Cursor, Copilot, claude.ai,
ChatGPT, and both Skills APIs.

Repo + verified downloads: [link]. Educational tooling, not financial
advice. Feedback welcome — especially the "tried X, got Y, expected Z"
kind.
