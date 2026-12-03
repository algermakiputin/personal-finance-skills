"""CI workflow tests: workflow files must stay parseable.

Guards the bug class that disabled the security workflow: an unquoted
": " inside a step name is a YAML syntax error, and GitHub then rejects
the whole file ("Invalid workflow file") without running any job.

Run: python3 -m unittest discover -s tests
"""

import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
WORKFLOWS = ROOT / ".github" / "workflows"
NAME_RE = re.compile(r"^(\s*-\s*name:\s*)(.+?)\s*$")


class WorkflowYamlTest(unittest.TestCase):
    def test_step_names_with_colons_are_quoted(self):
        paths = sorted(WORKFLOWS.glob("*.yml")) + sorted(WORKFLOWS.glob("*.yaml"))
        self.assertGreater(len(paths), 0, "no workflow files found")
        bad = []
        for path in paths:
            text = path.read_text(encoding="utf-8")
            for lineno, line in enumerate(text.splitlines(), 1):
                match = NAME_RE.match(line)
                if not match:
                    continue
                value = match.group(2)
                if value[:1] in ("\"", "'"):
                    continue  # quoted scalar: embedded colons are safe
                if ": " in value or value.endswith(":"):
                    bad.append("%s:%d: %s" % (path.name, lineno, line.strip()))
        self.assertEqual(bad, [])


if __name__ == "__main__":
    unittest.main()
