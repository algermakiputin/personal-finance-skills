# Release Verification

## v1.2.0 (2026-12-03)

Recorded from real runs on **2026-12-03** (local dev machine, macOS
Darwin arm64, Python 3.9.6; repo at `73001aa` plus the uncommitted
v1.2.0 work). Every command below was executed; outputs are quoted
verbatim where shown.

### 1. Unit + tooling tests

```bash
python3 -m unittest discover -s tests
```

Result:

```text
Ran 280 tests in 8.829s

OK
```

Breakdown: 144 carried from v1.1.0 + 83 `test_wave_c1` (82 engine/CLI
+ 1 engine-modules sync) + 16 `test_wave_c2` + 18 `test_wave_c3` + 19
`test_wave_c4` (frontmatter/version/disambiguation, content presence,
wrapper CLI end-to-end on new commands, cross-command rejection).

### 2. Validator

```bash
python3 tooling/validation/validate.py --root . --run-cli --strict
```

Result: `PASS: 0 error(s), 0 warning(s)` (exit 0). Covers all 16
skills, 32 wrapper scripts (16 feature + 16 ledger), and the CLI smoke
run.

### 3. Build (vendoring + deps)

```bash
python3 tooling/build/vendor.py check --root .
# PASS: all vendored copies match packages/finance-core.

python3 tooling/build/vendor.py check-deps --root .
# PASS: 151 file(s) use stdlib imports only, no network modules.
```

### 4. Packaging

```bash
python3 tooling/packaging/package.py --version 1.2.0
cd dist && shasum -a 256 -c SHA256SUMS
```

Result: `PASS: 34 zips + manifest.json + SHA256SUMS in dist`
(16 skill ZIPs + 16 prompt-kit ZIPs + bundle + templates). All 35
`shasum` lines `OK`. Manifest: `version 1.2.0`,
`engine_version 0.3.0`, 16 skills, 16 prompt kits. `dist/` total 2.3M.
Website `routes` derive from the skill list (fixed during release prep:
they previously covered only 6 skills).
Reproducibility confirmed: rebuild to a second directory produced
byte-identical files (`cmp` clean on all 36 outputs), and
`SHA256SUMS` itself hashes to
`1d281c2b41ba971faa524144e8d62a7d954d5045e361b5d6fd1a49a5240ba514`.

| File | Bytes | SHA-256 |
| ---- | ----- | ------- |
| budget-planner.zip | 67209 | `77dba58e6847f712a8930f35b05bd4e11235b1416b80107ba4eff7fbbbf69984` |
| debt-payoff-planner.zip | 67502 | `c9c7c3505d26bfb366b179d63a9a78cc55c7867828fff68fc7b0ea4f5238364b` |
| emergency-fund-planner.zip | 66960 | `0360ec75defa49aeb8d22d9d16bed982acadf609b6788dd91504c6be1335d087` |
| expense-analyzer.zip | 67650 | `0d26ab0ae8672b2982a7ef383bc52b14d4f6a514965fca1fe74f3de6611fc584` |
| financial-habit-coach.zip | 67500 | `792009519316eaa71029793c6ad0caccdb17cf0bb03157f25b553811b0ed455f` |
| financial-health-check.zip | 67555 | `92e57131285dfe38362712a7be0fa03eb89ee9f3c2eeb6ce4455d1a19d74726e` |
| financial-reset.zip | 67149 | `c21ac1301f2e163997f13d2321c047945e70fd015f1c6e20bdc5e63f578c450d` |
| financial-year-review.zip | 67562 | `5d6a442fea4077cad1f42390a835d40bd1832006915c0a1251ffbf62d73c356c` |
| gaming-hobby-finance.zip | 67570 | `9c4054178490906368e3146cf5bcb325f3cf7c860210f73d23ebb1783395c03e` |
| household-finance.zip | 67099 | `2a189b6bf5bd9c28853e7f135fd5d19a68241fe965be651f26925f84d6d76c8f` |
| net-worth-tracker.zip | 67105 | `c12c5c4fc9edfbaddc4afdbc972216b6e1f2dc37f1fbb6c5a533f1356f970e5b` |
| personal-finance-manager.zip | 67978 | `7d79da61466065658c9f8066a5694d67865f0d39c7ac8110e872f8751dfecd5d` |
| purchase-affordability.zip | 67176 | `4dde95ee540e729b69ac2217f4ad17a9d7ca2b5672f89ffc1f6a90e0b9d1912b` |
| safe-to-spend.zip | 67053 | `d122d1125ff1c47901c52da5b7281e4a7239a1c1242d57a74db2ee76af24ef30` |
| savings-planner.zip | 66950 | `f3d5dcfa0b3e07a3a3615d684e32deeb1245faab8438d4cca4c62d7a85b4d691` |
| subscription-auditor.zip | 67440 | `939bd1297c01e04f4ef279b8e889dc43f8df1b31177e8fb827622e4f23043921` |
| personal-finance-skills.zip | 1077128 | `ef8175730cdfad0b458daf24d532190b5735ef6214ac0735e5cba9e875919ebe` |
| chatgpt-personal-finance-kit.zip | 19882 | `a01720700cd9a2035ff9bf320a7d37ca93850e148d687477d6bc66d578646853` |
| chatgpt-debt-payoff-kit.zip | 10566 | `c5dcf95943b4f5d6c4a1d606d32f446415103b77fbc0ffc1fedad9db471ca099` |
| chatgpt-budget-planner-kit.zip | 7579 | `40abda1b970b48593114dba7051e992265c0110cbba74e9241e3142ff0defa35` |
| chatgpt-expense-analyzer-kit.zip | 7746 | `7462603f4dc584e7dc715c7100b9589ca644d28fb3e045f2935589773cae4909` |
| chatgpt-savings-planner-kit.zip | 7552 | `aa4c657b9ae2e28e65356a5c9c31ca12d7e2507325d836969b12e3ae002993eb` |
| chatgpt-safe-to-spend-kit.zip | 7467 | `682678d6720e941d1bd1a3f935c6feaaf55eba2d963339cf3b768ba227819ab5` |
| chatgpt-household-finance-kit.zip | 7519 | `98d019aeccc6827a087f23ca9e30202f1eee4808fa82c506ac5093e602594486` |
| chatgpt-financial-health-check-kit.zip | 7574 | `5f3997e7e9cca23e78166fd0be9b98cf3da4fbc3bd07ab89b6753409851e6027` |
| chatgpt-subscription-auditor-kit.zip | 7725 | `67fd6e18e101c5e23b6d0fbb99139bda34c3f8618e3b0e3b531b26fe71669c64` |
| chatgpt-financial-habit-coach-kit.zip | 7638 | `5c6ff8041690197d3e5aeff61a865193522f89913ecc4c4f10b634212e1746d3` |
| chatgpt-gaming-hobby-finance-kit.zip | 7391 | `2cde520d3492dfbb9fc21490558d63c96782f816c65b05928e84bc588f94f8c4` |
| chatgpt-financial-reset-kit.zip | 7760 | `454f61ed470c77281fd12407b8889fa952734ae5da93d84d75b6fa851ed719dc` |
| chatgpt-financial-year-review-kit.zip | 7602 | `c8156555c5a8518721220759d352e4deca7c42f91894c164e9f1912f750161e7` |
| chatgpt-emergency-fund-planner-kit.zip | 7548 | `dd3cc5baffa1728199a334d5f4213f09a48bb84bb3e6f9e590bf41d556446949` |
| chatgpt-purchase-affordability-kit.zip | 7447 | `511f7ea8c6d16a96cb8ca4d91c2b5df0f0bb90deb54410cf74a408a969fee1e6` |
| chatgpt-net-worth-tracker-kit.zip | 7492 | `61190353e7ff148efb1d631aed050dde7f4fa3ecb8110a8c129e536121cd44dd` |
| financial-templates.zip | 25377 | `e618a986537e83a4b1306bcbdad907c4e8bc777cca4a519bb855136810d84b14` |
| manifest.json | 35323 | `0d712637af951547d8754b1a54751a907759195ae882afc7f9ac0e65603abcbe` |

Layout checks unchanged: one top-level skill folder with `SKILL.md` at
its root per native ZIP; kits contain no `SKILL.md`. Skill ZIPs are
~67 KB — far under upload caps.

### 5. Description + version audit (new in v1.2.0)

All 14 new skills carry `metadata.version "1.2.0"`; both P0 skills stay
at `1.1.0` byte-identical (apart from the vendored engine sync). All 16
descriptions are within the 1024-char limit and carry trigger verbs
plus a disambiguation line; cross-wave overlaps were fixed with
disambiguation additions (budget-planner → household-finance,
expense-analyzer → subscription-auditor / financial-year-review /
net-worth-tracker / financial-health-check, savings-planner →
emergency-fund-planner, safe-to-spend → purchase-affordability,
financial-health-check → net-worth-tracker):

| Skill | Version | Description chars |
| ----- | ------- | ----------------- |
| personal-finance-manager | 1.1.0 | 626 |
| debt-payoff-planner | 1.1.0 | 556 |
| budget-planner | 1.2.0 | 792 |
| expense-analyzer | 1.2.0 | 930 |
| savings-planner | 1.2.0 | 781 |
| safe-to-spend | 1.2.0 | 832 |
| household-finance | 1.2.0 | 851 |
| financial-health-check | 1.2.0 | 917 |
| subscription-auditor | 1.2.0 | 898 |
| financial-habit-coach | 1.2.0 | 1022 |
| gaming-hobby-finance | 1.2.0 | 998 |
| financial-reset | 1.2.0 | 985 |
| financial-year-review | 1.2.0 | 986 |
| emergency-fund-planner | 1.2.0 | 900 |
| purchase-affordability | 1.2.0 | 914 |
| net-worth-tracker | 1.2.0 | 933 |

### 6. Security review (re-run for v1.2.0)

| Check | Method | Result |
| ----- | ------ | ------ |
| No network | `check-deps` AST scan (151 files) + grep for socket/urllib/requests/http/ssl | Pass — zero hits in `skills/` + `packages/` |
| No hidden collection | grep for telemetry/analytics in `skills/**/*.py` | Pass — zero hits |
| No dynamic exec | grep for `eval(`/`exec(`/`__import__`/`compile(` | Pass — hits are `re.compile` only (regex, reviewed) |
| P0 untouched | `git status` on P0 skill dirs | Pass — only the C1 `finance_core` vendored sync; no other P0 diffs |
| No secrets | validator secret-pattern scan | Pass — strict validator exit 0 |

Residual risks and explicitly-not-run items carry forward from v1.1.0
(see below); no new network, exec, or file-write surface was added in
v1.2.0 (prompt kits and docs only route between existing commands).

## v1.1.0 (2026-12-03)

Recorded from real runs on **2026-12-03**. Every command below was
executed; outputs are quoted verbatim where shown. (v1.0.0 was verified
the same way; its record lives in `CHANGELOG.md` history.)

### Environment (this run only)

- Machine: macOS Darwin arm64 (local dev machine)
- Python: 3.9.6
- Repo: `personal-finance-skills/` (uncommitted; no git repo
  initialized yet — see unresolved)

No cross-platform runs were performed locally. CI results below are
quoted from real GitHub Actions runs with run URLs as evidence.

### 1. Unit + tooling tests

Command:

```bash
python3 -m unittest discover -s tests
```

Result:

```text
Ran 144 tests in 1.295s

OK
```

Breakdown: 50 `test_finance_core`, 22 `test_skill_scripts`, 11
`test_tooling` (carried from v1.0.0) + 39 `test_ledger` (workspace
init/CRUD, transfer + debt-payment accounting, idempotency, budgets,
goals, reconcile, duplicates, reports, HV + generic CSV import,
commit gates, file-mode round-trip/backup/stale/corrupt/escape,
inline echo, export layout, multi-currency, migration, CLI errors) +
22 `test_providers` (conversation records, all 9 MCP tool parsers,
truncation/unparsed/unknown-tool handling, scope matrix, freshness
states).

CI confirmation: `tests` workflow manually dispatched on `main`
(`567532d`) — **success** across the Ubuntu × Python 3.10–3.13 matrix,
including vendor-match and stdlib-only checks. Evidence:
`https://github.com/algermakiputin/personal-finance-skills/actions/runs/46946132074`.

### 2. Validator

```bash
python3 tooling/validation/validate.py --run-cli --strict
```

Result: `PASS: 0 error(s), 0 warning(s)` (exit 0). Covers the two new
`ledger-guide.md` / `connected-mode.md` references and the new
`ledger.py` wrappers.

### 3. Build (vendoring + deps)

```bash
python3 tooling/build/vendor.py check --root .
# PASS: all vendored copies match packages/finance-core.

python3 tooling/build/vendor.py check-deps --root .
# PASS: 25 file(s) use stdlib imports only, no network modules.
```

Also verified with `diff -r`: both
`skills/*/scripts/finance_core` trees are byte-identical to
`packages/finance-core/finance_core` (7 modules now, incl. `ledger.py`
+ `providers.py`).

### 4. Packaging

```bash
python3 tooling/packaging/package.py --version 1.1.0
cd dist && shasum -a 256 -c SHA256SUMS
```

All 7 lines `OK`. Reproducibility confirmed: packaging run twice back
to back produced byte-identical `SHA256SUMS` (plus the
`test_reproducible_rebuild` unit test).

| File | Bytes | SHA-256 |
| ---- | ----- | ------- |
| personal-finance-manager.zip | 48735 | `966359529c575bdf433fde423f759c93d787c1d626ccecd431e7dbe38f589668` |
| debt-payoff-planner.zip | 48259 | `e9b95364f51e4b226b40addedb9aadc3ac9cbed9f14e39ed7384bc4fc32925c4` |
| personal-finance-skills.zip | 96972 | `4f29df79807ff7b8335a6bbc523c5d0507bfc8d50c0748c708af75e860f11fdf` |
| chatgpt-personal-finance-kit.zip | 19278 | `f3a65d8f3c655bc918fabf8a00cf24609a4a19c9edbabe869ed549599fabfda6` |
| chatgpt-debt-payoff-kit.zip | 9964 | `1fa1da4657a8ad7e8a9260e45d33a5ee78666a2558335485f260128e2f7d4ab0` |
| financial-templates.zip | 9729 | `fb02f4e550a5ad5152656395ded834e9dd0751ac512576c48c687752c092da05` |
| manifest.json | 5498 | `48195607baf2f33aba464d4a471dafb830909e823e54a37d97e524f69223a5d2` |

Layout checks unchanged: one top-level skill folder with `SKILL.md` at
its root per native ZIP; kits contain no `SKILL.md`. Skill ZIPs are
~48 KB — far under upload caps.

### 5. Security review

| Check | Method | Result |
| ----- | ------ | ------ |
| No network | `check-deps` AST scan (25 files) + grep for socket/urllib/requests/http/ssl | Pass — zero hits in `skills/` + `packages/` |
| No hidden collection | grep for telemetry/analytics/tracking/beacon in code | Pass — zero hits |
| No shell-from-data | grep for `os.system`, `popen`, `subprocess` in shipped code | Pass — `subprocess` only in `tooling/validation` (`--run-cli` smoke test on local wrapper paths) and tests |
| No dynamic exec | validator `eval`/`exec`/`__import__`/`compile` AST check | Pass — grep hits are `re.compile` only (regex, reviewed) |
| Confined file writes | new in v1.1.0: `os.replace`/`makedirs` appear only in `finance_core/ledger.py`; `_confine` unit test + report-name traversal test | Pass — writes stay inside the user-named dir, allowlisted names |
| Stale/corrupt safety | unit tests: stale refusal, corrupt manifest, invalid-never-saved, backup kept | Pass |
| Schema discipline | invalid JSON → exit 2, cross-command rejection, Decimal strings, confirm-gated deletes | Pass (unit tests) |
| Safe files | CSV formula-injection scan + ledger export guard/round-trip | Pass |
| No secrets | validator secret-pattern scan + manual review | Pass — zero hits |
| Minimal deps | engine + skills stdlib-only | Pass — zero runtime third-party deps |
| Reproducible + checksums | fixed mtime/perms/sorted entries, `SHA256SUMS` verified | Pass — rebuild byte-identical |

Residual risks: skills are executable content — install only from
sources you trust (`SECURITY.md`); pasted files are untrusted by
design; prompt-injection defenses mitigate, not prove; the Hunter
Vault MCP audit records one P0 finding in the *Hunter Vault* repo
(committed production secrets — rotation required, values never
quoted here; see `docs/mcp-security-review.md`).

### 6. Naming validation (new in v1.1.0)

Direct checks 2026-12-02: GitHub `algermakiputin/personal-finance-skills`
404 (free), PyPI 404 (free), npm 404 (free). Collision found:
`skilldb.dev/skills/personal-finance-skills` (unrelated 11-doc prompt
collection). USPTO/EUIPO screen still not performed. Full record:
`docs/naming-validation.md`.

### 7. Explicitly NOT run

- Push-triggered CI runs: `push` events had not dispatched any runs as
  of `567532d` (manual `workflow_dispatch` works; see run above). Under
  investigation — next push is the test.
- `validate-skills`, `security`, `package` workflows: not yet run
  (manually dispatchable from the Actions tab).
- Windows installs and macOS/Windows interpreters beyond local 3.9.6.
  (Ubuntu + 3.10–3.13 covered by the green `tests` matrix.)
- Real claude.ai / ChatGPT / API skill uploads or MCP connection flows
  (ChatGPT MCP path UNVERIFIED; Claude path per Hunter Vault's own
  checklist, not re-run here).
- `pip-audit` / Gitleaks (CI-only steps).
- Live MCP tests against a test account (proposed matrix in
  `docs/mcp-security-review.md`).
- Trademark screening (see §6).

### Unresolved (carried forward)

- Git init + own remote for `personal-finance-skills/` not done (the
  directory is still not a git repo; publishing needs your approval —
  remote writes are out of scope for this task).
- Rotate the leaked Hunter Vault MCP secrets + purge history (P0, in
  the Hunter Vault repo, not this one).
