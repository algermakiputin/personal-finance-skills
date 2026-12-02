# Website Integration

How huntervault.app presents these skills without becoming thin SEO.

## Routes

| Route | Purpose |
| ----- | ------- |
| `/skills` | Index: both skills side by side, skill-vs-kit explainer, install entry points, link to GitHub + manifest |
| `/skills/personal-finance-manager` | Skill page: what it computes, worked example, install tabs per platform, template downloads, FAQ |
| `/skills/debt-payoff-planner` | Skill page: snowball vs avalanche explainer with a real comparison table, install tabs, FAQ |
| `/integrations` | Index: skills (downloadable, no account) vs connections (authenticated, optional) — what each means, side by side |
| `/integrations/chatgpt` | ChatGPT: skill install paths + MCP developer-mode status (UNVERIFIED until a verified run is recorded) |
| `/integrations/claude` | Claude: skill install paths + custom-connector MCP setup with consent/scope notes |
| `/integrations/mcp` | The MCP connection itself: endpoint, OAuth + scopes, the 9 tools, freshness limits, disconnect/revoke, troubleshooting |

No other skill URLs. Future skills (see `expansion-guide.md`) each get
one `/skills/<name>` page under the same template — never tag soup,
never one page per keyword. Integration pages ship only when their
content is verified: no page may describe a connection flow that has
not been run end to end (the ChatGPT flow is pending at v1.1.0).

## Page sections (both skill pages)

1. **What it does** — concrete verbs and outputs (not "AI-powered").
2. **Worked example** — a real engine run with inputs, outputs, and the
   assumptions list, copied from `examples/conversations/`. This is the
   anti-thin-content core: every claim on the page must trace to a
   runnable command or a shipped file.
3. **Install tabs** — Claude Code, claude.ai, Codex, Cursor, Copilot,
   ChatGPT, API; each tab shows the exact commands/paths from
   `docs/installation/`. Include the "no Skills support?" fallback link
   to the prompt kit.
4. **Verify** — checksum block: filename, size, full SHA-256 from
   `manifest.json`, plus the `sha256sum -c` command.
5. **Templates & examples** — direct download links to the relevant
   slice of `financial-templates.zip` contents.
6. **FAQ** — 4–6 genuine questions (is it financial advice? where does
   my data go? why are chat-only figures estimates? which platforms run
   exact math?). No keyword-stuffed filler questions.
7. **Source + license** — GitHub repo, MIT, changelog link.

## Page sections (integration pages)

1. **Skills vs connections** — the core distinction: skills are free
   downloads that work with facts you provide; the MCP connection is an
   optional authenticated link to your synced Hunter Vault data. One
   never requires the other.
2. **What it can and cannot do** — the 9 real tools with honest limits
   (synced data only, UTC months, 50-row caps, budget rows lack
   currency, no transfer/budget/debt-payment/goal writes), traced to
   `docs/mcp-tool-inventory.md`.
3. **Privacy** — OAuth scopes, read-only default, what the server sees
   and logs (and what it never logs), disconnect/revoke steps.
4. **Setup** — the verified per-platform flow from
   `docs/installation/mcp-connect.md`, including the read-only test
   query. No one-click claims unless the platform truly offers them.
5. **Freshness** — offline-first caveats: device-only data invisible,
   unknown sync time stated, staleness shown in reports.

## Manifest usage

- Publish `dist/manifest.json` at
  `https://huntervault.app/skills/manifest.json` on every release
  (mechanical copy of the tagged `dist/manifest.json`; never hand-edit).
- Pages render versions, sizes, and SHA-256 values **from the manifest**
  at build time — no hardcoded hashes in page source.
- The `/skills` index renders the `install` map and the `kinds`
  (native skill vs prompt kit) explainer from the manifest so wording
  can never drift from the shipped artifacts.
- Validate at build: fetch manifest, check `schema_version == "1.0"`,
  confirm every `files[]` entry resolves under the release download
  base, fail the build otherwise.

## No thin SEO

- No programmatic keyword pages, no `/skills/<method>-calculator`
  doorway variants, no auto-generated "best X" listicles.
- Every page must add something the repo doesn't already say better —
  otherwise link to the repo instead of duplicating it.
- `robots.txt`: allow the three routes; no sitemap entries for
  fragments, tags, or search results.
- Structured data: `SoftwareApplication` with `offers.price = 0`,
  `license`, and `downloadUrl` per page. No fake ratings, reviews,
  or download counts — ever.
