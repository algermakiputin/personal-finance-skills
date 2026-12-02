# Release Verification — v1.1.0

Recorded from real runs on **2026-12-03**. Every command below was
executed; outputs are quoted verbatim where shown. (v1.0.0 was verified
the same way; its record lives in `CHANGELOG.md` history.)

## Environment (this run only)

- Machine: macOS Darwin arm64 (local dev machine)
- Python: 3.9.6
- Repo: `personal-finance-skills/` (uncommitted; no git repo
  initialized yet — see unresolved)

No cross-platform runs were performed locally. CI results below are
quoted from real GitHub Actions runs with run URLs as evidence.

## 1. Unit + tooling tests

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

## 2. Validator

```bash
python3 tooling/validation/validate.py --run-cli --strict
```

Result: `PASS: 0 error(s), 0 warning(s)` (exit 0). Covers the two new
`ledger-guide.md` / `connected-mode.md` references and the new
`ledger.py` wrappers.

## 3. Build (vendoring + deps)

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

## 4. Packaging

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

## 5. Security review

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

## 6. Naming validation (new in v1.1.0)

Direct checks 2026-12-02: GitHub `algermakiputin/personal-finance-skills`
404 (free), PyPI 404 (free), npm 404 (free). Collision found:
`skilldb.dev/skills/personal-finance-skills` (unrelated 11-doc prompt
collection). USPTO/EUIPO screen still not performed. Full record:
`docs/naming-validation.md`.

## 7. Explicitly NOT run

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

## Unresolved (carried forward)

- Git init + own remote for `personal-finance-skills/` not done (the
  directory is still not a git repo; publishing needs your approval —
  remote writes are out of scope for this task).
- Rotate the leaked Hunter Vault MCP secrets + purge history (P0, in
  the Hunter Vault repo, not this one).
