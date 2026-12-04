"""Check credential persistence without using real credentials."""
import contextlib
import io
import json
import os
import stat
import subprocess
import sys
import tempfile
import unittest
import warnings
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import configure_key


class CredentialTests(unittest.TestCase):
    def save(self, directory, agent, key):
        output = io.StringIO()
        with patch.object(configure_key, "config_dir", return_value=directory), \
                patch.object(configure_key.getpass, "getpass", return_value=key), \
                patch.object(sys, "argv", ["configure_key.py", "--agent", agent]), \
                contextlib.redirect_stdout(output):
            self.assertEqual(configure_key.main(), 0)
        self.assertNotIn(key, output.getvalue())
        return output.getvalue()

    def save_from_stdin(self, directory, agent, value):
        environment = {"XDG_CONFIG_HOME": str(directory)}
        if os.name == "nt":
            environment["SystemRoot"] = os.environ["SystemRoot"]
        return subprocess.run(
            [sys.executable, "-X", "utf8", str(ROOT / "configure_key.py"),
             "--agent", agent, "--stdin"],
            input=value, capture_output=True, text=True, env=environment, timeout=10,
        )

    def test_stdin_saves_key_in_shared_credentials_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            directory = Path(tmp)
            key = "sk-offline-chat"
            result = self.save_from_stdin(directory, "HydroGLM", f"{key}\n")
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn("Saved the HydroGLM key", result.stdout)
            self.assertNotIn(key, result.stdout + result.stderr)
            path = directory / "hydroglm-mcp" / "credentials.json"
            self.assertEqual(json.loads(path.read_text(encoding="utf-8")), {"hydroglm": key})
            self.save(path.parent, "HydroGLM-plus", "sk-offline-plus")
            data = json.loads(path.read_text(encoding="utf-8"))
            self.assertEqual(data, {"hydroglm": key, "hydroglm_plus": "sk-offline-plus"})
            if os.name != "nt":
                self.assertEqual(stat.S_IMODE(path.stat().st_mode), 0o600)

    def test_stdin_rejects_invalid_input_without_replacing_saved_key(self):
        with tempfile.TemporaryDirectory() as tmp:
            directory = Path(tmp)
            path = directory / "hydroglm-mcp" / "credentials.json"
            self.save(path.parent, "HydroGLM", "sk-offline-existing")
            existing = path.read_bytes()
            for value in ("", "wrong-offline-key\n", "sk-offline-new\nextra\n"):
                with self.subTest(value=value):
                    result = self.save_from_stdin(directory, "HydroGLM", value)
                    self.assertEqual(result.returncode, 2)
                    if value:
                        self.assertNotIn(value.splitlines()[0], result.stderr)
                    self.assertEqual(path.read_bytes(), existing)

    def test_manual_input_fails_if_echo_cannot_be_disabled(self):
        def warn_about_echo(prompt):
            warnings.warn("Password input may be echoed.", configure_key.getpass.GetPassWarning)

        with tempfile.TemporaryDirectory() as tmp:
            directory = Path(tmp) / "credentials"
            errors = io.StringIO()
            with patch.object(configure_key, "config_dir", return_value=directory), \
                    patch.object(configure_key.getpass, "getpass", side_effect=warn_about_echo), \
                    patch.object(sys, "argv", ["configure_key.py", "--agent", "HydroGLM"]), \
                    contextlib.redirect_stderr(errors), self.assertRaises(SystemExit) as caught:
                configure_key.main()
            self.assertEqual(caught.exception.code, 2)
            self.assertIn("Hidden input is unavailable", errors.getvalue())
            self.assertFalse(directory.exists())

    def test_saving_plus_retains_legacy_hydroglm_key(self):
        with tempfile.TemporaryDirectory() as tmp:
            directory = Path(tmp) / "credentials"
            self.save(directory, "HydroGLM", "sk-offline-one")
            self.save(directory, "HydroGLM-plus", "sk-offline-two")
            file = directory / "credentials.json"
            data = json.loads(file.read_text(encoding="utf-8"))
            self.assertEqual(data, {"hydroglm": "sk-offline-one", "hydroglm_plus": "sk-offline-two"})
            if os.name != "nt":
                self.assertEqual(stat.S_IMODE(file.stat().st_mode), 0o600)

    def test_windows_branch_avoids_unix_fchmod(self):
        with tempfile.TemporaryDirectory() as tmp:
            directory = Path(tmp) / "windows-credentials"
            with patch.object(configure_key.os, "name", "nt"), \
                    patch.object(configure_key.os, "fchmod", create=True,
                                 side_effect=AssertionError("Unix-only fchmod must not run")):
                output = self.save(directory, "HydroGLM", "sk-offline-windows")
            self.assertIn("Windows", output)
            self.assertTrue((directory / "credentials.json").is_file())


if __name__ == "__main__":
    unittest.main()
