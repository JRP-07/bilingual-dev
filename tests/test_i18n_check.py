import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


SCRIPT = Path(__file__).parents[1] / "skills/bilingual-dev/scripts/i18n_check.py"


class I18nAllowlistTests(unittest.TestCase):
    def run_check(self, source, target, allowlist=None):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            source_path = root / "en.json"
            target_path = root / "es.json"
            source_path.write_text(json.dumps(source), encoding="utf-8")
            target_path.write_text(json.dumps(target), encoding="utf-8")
            command = [sys.executable, str(SCRIPT)]
            if allowlist is not None:
                allowlist_path = root / "allowlist.json"
                allowlist_path.write_text(json.dumps(allowlist), encoding="utf-8")
                command.extend(["--allowlist", str(allowlist_path)])
            command.extend([str(source_path), str(target_path)])
            return subprocess.run(
                command,
                capture_output=True,
                text=True,
                check=False,
            )

    def test_allowlisted_identical_value_is_suppressed(self):
        result = self.run_check(
            {"brand": "Acme product"},
            {"brand": "Acme product"},
            {"brand": "Brand name stays in English"},
        )

        self.assertEqual(result.returncode, 0)
        self.assertNotIn("Identical to source", result.stdout)

    def test_allowlist_does_not_suppress_placeholder_mismatch(self):
        result = self.run_check(
            {"legacy": "Hello {name}"},
            {"legacy": "Hello"},
            {"legacy": "Reviewed legacy format"},
        )

        self.assertEqual(result.returncode, 1)
        self.assertIn("legacy: missing {name}", result.stdout)

    def test_unlisted_identical_value_warns_and_placeholder_mismatch_errors(self):
        result = self.run_check(
            {"same": "Open settings", "missing_name": "Hello {name}"},
            {"same": "Open settings", "missing_name": "Hello"},
        )

        self.assertEqual(result.returncode, 1)
        self.assertIn("same", result.stdout)
        self.assertIn("missing_name: missing {name}", result.stdout)

    def test_allowlist_does_not_suppress_missing_or_empty_errors(self):
        result = self.run_check(
            {"missing": "Missing value", "empty": "Empty value"},
            {"empty": ""},
            {"missing": "Reviewed", "empty": "Reviewed"},
        )

        self.assertEqual(result.returncode, 1)
        self.assertIn("Missing keys (1)", result.stdout)
        self.assertIn("Empty values (1)", result.stdout)


if __name__ == "__main__":
    unittest.main()
