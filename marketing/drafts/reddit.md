# Draft: Reddit

**Title:** I made my AI show its budget math — every figure computed by tested code (free, open-source)

**Body:**
I kept catching chatbots doing money arithmetic slightly wrong — totals
that look right but aren't. So I built two Agent Skills (MIT, no
accounts, offline) that work differently: the model talks, but a small
Python engine does every calculation with decimal precision and lists
its assumptions.

Example: give it three cards and ask snowball vs avalanche. You get both
schedules, total interest each way, the debt-free date — and if a minimum
payment doesn't cover monthly interest, it says "non-amortizing" instead
of inventing a payoff date.

What's included: the 2 skills (Claude Code / Codex / Cursor / Copilot /
claude.ai / ChatGPT / APIs), 8 CSV templates, 12 worked conversations,
install guides per platform, and copy-paste prompt kits for free chat.

Repo + verified downloads: [GitHub link]. Checksums included
(`sha256sum -c SHA256SUMS`). Educational tooling, not financial advice.

Happy to walk through the formulas or the Agent Skills format — ask away.
