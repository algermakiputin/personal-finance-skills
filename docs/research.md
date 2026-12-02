# Research Notes

Consolidated from prior research (verification date 2026-12-02).
Every claim keeps its source; items that could not be verified are marked
**UNVERIFIED**.

## 1. Agent Skills specification core

- A skill is a directory containing a required `SKILL.md` (YAML frontmatter
  + Markdown body). Required frontmatter: `name` (1–64 chars, lowercase
  alphanumeric + hyphens, no leading/trailing/consecutive hyphens, must
  match parent directory) and `description` (1–1024 chars, non-empty,
  what + when). Optional: `license`, `compatibility` (≤500 chars),
  `metadata` (string map), `allowed-tools` (experimental).
  Source: <https://agentskills.io/specification.md> (2026-12-02).
- Suggested layout: `skill-name/{SKILL.md, scripts/, references/, assets/}`.
  Progressive disclosure: metadata ~100 tokens, `SKILL.md` body <5000
  tokens / <500 lines recommended, resources loaded on demand. File
  references relative to skill root, one level deep.
  Source: same spec (2026-12-02).
- Scripts: self-contained executable code; supported languages depend on
  the agent (Python/Bash/JS common). One-off runners (`uvx`, `pipx`,
  `npx`, …), PEP 723 inline deps. Rules: relative paths, non-interactive
  only, `--help`, structured stdout vs stderr, distinct exit codes,
  idempotency, output-size caps.
  Source: <https://agentskills.io/skill-creation/using-scripts.md> + spec (2026-12-02).
- Client implementation: 3-tier loading, scan project + user scopes,
  `.agents/skills` convention (+ `.claude/skills` fallback), discovery =
  subdirs containing exactly `SKILL.md`, project overrides user, trust-gate
  project skills, lenient validation. Spec does NOT mandate install
  locations.
  Source: <https://agentskills.io/client-implementation/adding-skills-support.md> (2026-12-02).

## 2. Competitors — open-source personal finance AI skills/agents

- `genspark-ai/genoffice` skill `personal-finance` (Apache-2.0, repo
  12,590 stars / 1,758 forks, updated 2026-11-18): income/spending/goals →
  monthly budget + savings plan as Excel workbook; install via
  `npx skills add genspark-ai/genoffice --skill personal-finance`.
  Source: <https://www.claudecodeagents.com/skills/personal-finance> (2026-12-02).
- `googlarz/finance-assistant` (MIT): personal finance copilot, 6 locales,
  36 bank formats, Monte Carlo FIRE; claude.ai, Claude Code, Cowork.
  Source: <https://github.com/googlarz/finance-assistant> (2026-12-02).
- `kylesean/finvo` (AGPL-3.0): self-hosted AI expense tracker + finance
  agent with plugin/skill engine.
  Source: <https://github.com/kylesean/finvo> (2026-12-02).
- `open-net-worth-ai/open-net-worth` (AGPL-3.0, PyPI `open-net-worth`):
  self-hosted multi-currency ledger + zero-based envelope budgets +
  investment book + agent operating via guarded tools.
  Sources: <https://brain.nathanputnam.com/blog/open-net-worth-ai/open-net-worth/> and
  <https://pypi.org/project/open-net-worth/0.1.20/> (2026-12-02).
- `bill10/finnamon` (MIT): alerts, AI categories, charts, Fetch-by-AI.
  Source: <https://github.com/bill10/finnamon> (2026-12-02).
- `bprigent Bud-a`: open-source local-first budget app on Claude Code
  with 3 finance sub-agents.
  Source: <https://www.bprigent.com/article/open-source-ai-budgeting-app-claude-cod> (2026-12-02).
- Marketplace skills: `afrexai-personal-finance` (dvcrn),
  JoelLewis/finance_skills, coreyhaines31/makerskills
  (`personal-cfo`/`company-cfo`), GAJETOso/financeskills (48 skills, MIT).
  Sources: claudecodeagents.com, skillget.dev, agskills.dev,
  consultance.ai (2026-12-02).

## 3. Competitors — finance calculation libraries

- `financial-debt-optimizer` (PyPI, BSD-3-Clause): avalanche + snowball.
  Source: <https://pypi.org/project/financial-debt-optimizer/2.0.1/> (2026-12-02).
- `node-debt-snowball` (npm): strategies `avalanche` (default) / `snowball`.
  Source: <https://snyk.io/advisor/npm-package/node-debt-snowball> (2026-12-02).
- `elaysuu/debt-snowball-calculator` (vanilla JS), EveryCalc
  `calculate_debt_payoff` MCP tool, CalcOpenly/LogicLibrary/HuSir.
  Sources: dev.to, glama.ai, husir.org (2026-12-02).

## 4. Skill discovery / activation best practices

- Description is the trigger: agents see only name + description until a
  task matches, then load the body. Put trigger phrases, verbs, file
  extensions, and scenarios in the description. Keep `SKILL.md` short
  (<500 lines), progressive disclosure, deterministic parsing in `scripts/`.
  Install paths `~/.claude/skills` (personal) / `.claude/skills`
  (project); `allowed-tools` is experimental — do not rely on it for
  security.
  Sources: roughworks.ca, aiagentslab.com, zicq.com, blakecrosley.com,
  gist mellanon (2026-12-02).

## 5. Security / privacy risks

- OWASP LLM Top 10 2026: LLM01 Prompt Injection is #1; indirect injection
  via documents/RAG/MCP output; mitigate via least-privilege tools,
  untrusted-data delimiters, deterministic policy checks, human approval
  for privileged actions. Sources: nirmata.com, stacksheriff.com,
  elith.ai, devopsness.com (2026-12-02).
- CSV/PDF prompt injection is practical (Flowise CSV Agent advisory
  GHSA-3hjv-c53m-58jj). Source: CVE-archiver PDF mirror (2026-12-02) —
  original GitHub advisory page not directly fetched (**UNVERIFIED**
  against primary).
- Hidden Unicode instruction injection in skill files.
  Source: CSA research note 2026-03-10 (2026-12-02).
- Skill supply-chain risk: skills are executable content; vet like a
  dependency. Sources: think.ke playbook, Palo Alto tech brief (2026-12-02).
- Formula/CSV injection (CWE-1236): neutralize cells starting with
  `= + - @`, tab, CR, LF, fullwidth variants. Sources: OWASP, dev.to,
  appsecbrief.com, cataloginspect.com (2026-12-02).
- Credential harvesting / excessive agency patterns.
  Source: EuroSP'26 poster (2026-12-02).
- `allowed-tools` can pre-approve commands; keep credentials + state
  changes in app code under least privilege. Sources: socket.dev,
  devaiopshub.com (2026-12-02).

## 6. Naming

- No exact repo named `personal-finance-skills` found via web search
  (2026-12-02), but GitHub code search was NOT directly queried —
  **UNVERIFIED**, recommend a direct github.com search before claiming.
- Skill name `personal-finance` is TAKEN and popular (genspark-ai).
  Adjacent taken: `afrexai-personal-finance`, `finance-psychology`,
  `personal-cfo`, `finance_skills`. This repo uses distinct skill names
  (`personal-finance-manager`, `debt-payoff-planner`).
  Source: claudecodeagents.com, skillary index (2026-12-02).
- No trademark search performed (USPTO/EUIPO) — **UNVERIFIED**.
  No PyPI/npm registry-availability check for matching package names —
  **UNVERIFIED**.
