# Build tooling

`vendor.py` keeps each skill standalone by vendoring `finance_core`
from `packages/finance-core` into `skills/*/scripts/finance_core`.
Stdlib only.

```bash
python3 tooling/build/vendor.py check        # fail on drift (CI gate)
python3 tooling/build/vendor.py sync         # copy package -> skills
python3 tooling/build/vendor.py check-deps   # stdlib-only, no network
```

Rules: every skill ships its own byte-identical engine copy (no shared
install step, no network fetch), and every `.py` under the engine and
skill scripts must import stdlib modules only. `sync` is the only writer;
after sync it re-runs `check` so drift is impossible to miss.
