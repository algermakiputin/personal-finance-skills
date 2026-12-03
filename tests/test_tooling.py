"""Tooling tests: validator, vendor checks, and packaging layouts.

Run: python3 -m unittest discover -s tests
"""

import hashlib
import json
import subprocess
import sys
import unittest
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tooling" / "packaging"))
sys.path.insert(0, str(ROOT / "tooling" / "validation"))
sys.path.insert(0, str(ROOT / "tooling" / "build"))
import package as packager
import validate as validator_mod
import vendor as vendor_mod


class ValidatorTest(unittest.TestCase):
    def test_validator_passes_strict_with_cli(self):
        proc = subprocess.run(
            [sys.executable, str(ROOT / "tooling" / "validation" / "validate.py"),
             "--root", str(ROOT), "--run-cli", "--strict"],
            capture_output=True, timeout=120, text=True)
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        self.assertIn("PASS", proc.stdout)

    def test_validator_json_shape(self):
        proc = subprocess.run(
            [sys.executable, str(ROOT / "tooling" / "validation" / "validate.py"),
             "--root", str(ROOT), "--json"],
            capture_output=True, timeout=120, text=True)
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        body = json.loads(proc.stdout)
        self.assertTrue(body["ok"])
        self.assertEqual(body["errors"], [])


class VendorTest(unittest.TestCase):
    def test_check_passes(self):
        proc = subprocess.run(
            [sys.executable, str(ROOT / "tooling" / "build" / "vendor.py"),
             "check", "--root", str(ROOT)],
            capture_output=True, timeout=60, text=True)
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)

    def test_check_deps_passes(self):
        proc = subprocess.run(
            [sys.executable, str(ROOT / "tooling" / "build" / "vendor.py"),
             "check-deps", "--root", str(ROOT)],
            capture_output=True, timeout=60, text=True)
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)

    def test_engine_modules_match_validator(self):
        self.assertEqual(validator_mod.ENGINE_MODULES,
                         vendor_mod.ENGINE_MODULES)


class PackagingTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        proc = subprocess.run(
            [sys.executable, str(ROOT / "tooling" / "packaging" / "package.py"),
             "--root", str(ROOT), "--version", "1.1.0"],
            capture_output=True, timeout=180, text=True)
        if proc.returncode != 0:
            raise AssertionError(proc.stdout + proc.stderr)

    def test_expected_files(self):
        for name in ("personal-finance-manager.zip", "debt-payoff-planner.zip",
                     "personal-finance-skills.zip",
                     "chatgpt-personal-finance-kit.zip",
                     "chatgpt-debt-payoff-kit.zip",
                     "financial-templates.zip",
                     "manifest.json", "SHA256SUMS"):
            self.assertTrue((ROOT / "dist" / name).is_file(), name)

    def test_skill_zip_single_root_layout(self):
        for skill in ("personal-finance-manager", "debt-payoff-planner"):
            with zipfile.ZipFile(ROOT / "dist" / ("%s.zip" % skill)) as handle:
                names = handle.namelist()
            self.assertIn("%s/SKILL.md" % skill, names)
            roots = {n.split("/")[0] for n in names if "/" in n}
            self.assertEqual(roots, {skill})

    def test_kits_are_not_skills(self):
        for kit in ("chatgpt-personal-finance-kit", "chatgpt-debt-payoff-kit"):
            with zipfile.ZipFile(ROOT / "dist" / ("%s.zip" % kit)) as handle:
                names = handle.namelist()
            self.assertFalse(any(n.endswith("SKILL.md") for n in names), kit)
            self.assertTrue(any(n.endswith("README.txt") for n in names), kit)
            self.assertTrue(any("/prompts/system-prompt.md" in n for n in names),
                             kit)

    def test_bundle_has_both_skills(self):
        with zipfile.ZipFile(ROOT / "dist" / "personal-finance-skills.zip") as handle:
            names = handle.namelist()
        self.assertIn("personal-finance-manager/SKILL.md", names)
        self.assertIn("debt-payoff-planner/SKILL.md", names)

    def test_manifest_fields(self):
        manifest = json.loads((ROOT / "dist" / "manifest.json").read_text())
        for key in ("schema_version", "name", "version", "license",
                    "repository", "skills", "prompt_kits", "files",
                    "install", "website", "kinds"):
            self.assertIn(key, manifest, key)
        self.assertEqual(len(manifest["skills"]), len(packager.SKILLS))
        self.assertEqual(len(manifest["prompt_kits"]), len(packager.KITS))
        self.assertIn("/skills/personal-finance-manager",
                      manifest["website"]["routes"])

    def test_sums_match(self):
        sums = (ROOT / "dist" / "SHA256SUMS").read_text().splitlines()
        expected = len(packager.SKILLS) + len(packager.KITS) + 3
        self.assertGreaterEqual(len(sums), expected)
        for line in sums:
            digest, name = line.split()
            data = (ROOT / "dist" / name).read_bytes()
            self.assertEqual(hashlib.sha256(data).hexdigest(), digest, name)

    def test_reproducible_rebuild(self):
        before = {p.name: hashlib.sha256(p.read_bytes()).hexdigest()
                  for p in (ROOT / "dist").glob("*.zip")}
        proc = subprocess.run(
            [sys.executable, str(ROOT / "tooling" / "packaging" / "package.py"),
             "--root", str(ROOT), "--version", "1.1.0"],
            capture_output=True, timeout=180, text=True)
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        for name, digest in before.items():
            data = (ROOT / "dist" / name).read_bytes()
            self.assertEqual(hashlib.sha256(data).hexdigest(), digest, name)


if __name__ == "__main__":
    unittest.main()
