# Draft: Product Hunt

**Tagline:** Agent skills that show their budget math — computed, not guessed.

**Description:**
Personal Finance Skills are two free, open-source Agent Skills (budgeting
+ debt payoff) backed by a deterministic Python engine. Ask your AI about
cash flow or snowball-vs-avalanche and every number comes from tested
code with its assumptions listed — including honest "this payment never
pays off" verdicts. Offline, no accounts, MIT licensed. Works with Claude
Code, Codex, Cursor, Copilot, claude.ai, ChatGPT, and both Skills APIs;
manual prompt kits included for chat without Skills support.

**Maker comment:**
Hi! I built this because AI money math fails silently — a wrong total
looks exactly like a right one. So the skills route every figure through
a small stdlib-only engine (144 tests, reproducible checksummed builds).
Try asking for a payoff schedule where the minimum doesn't cover the
interest: instead of inventing a debt-free date, it tells you the debt
doesn't amortize and what to do next. Happy to answer anything about the
formulas, the Agent Skills format, or the install paths.
