# Validation tooling

`validate.py` is the release gate. Stdlib only, no installs.

```bash
python3 tooling/validation/validate.py --run-cli        # full gate
python3 tooling/validation/validate.py --json --strict  # CI / machine output
```

Checks: frontmatter (6-field allowlist, name shape, name==dir,
description 1–1024 chars without XML, compatibility ≤500,
metadata.version semver), structure (SKILL.md + scripts/ + references/ +
assets/, required refs, non-empty assets, SKILL.md <500 lines), refs
(relative, inside skill root), scripts (stdlib-only AST imports, no
network modules, no `eval`/`exec`/`__import__`), vendored-engine drift,
CSV formula-injection safety + `.md` docs, high-confidence secret
patterns, and upload size caps (single file ≤25 MB, skill <30 MB
uncompressed, <500 files). `--run-cli` also exercises each wrapper's
`--help` and `--list-commands`.

Exit 0 on pass, 1 on failure. Warnings fail only with `--strict`.
See `docs/release-verification.md` for the latest recorded run.
