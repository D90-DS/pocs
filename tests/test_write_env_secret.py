from __future__ import annotations

import stat
import tempfile
import unittest
from pathlib import Path

import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

from write_env_secret import SecretWriteError, update_env_text, write_secret  # noqa: E402


class WriteEnvSecretTests(unittest.TestCase):
    def test_update_env_text_adds_secret_without_removing_comments(self) -> None:
        updated = update_env_text("# local env\nOPENAI_API_KEY=old\n", "OPENAI_API_KEY", "new-secret")

        self.assertIn("# local env", updated)
        self.assertIn('OPENAI_API_KEY="new-secret"', updated)
        self.assertNotIn("old", updated)

    def test_write_secret_creates_owner_only_env_file(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            env_file = Path(tmp) / ".env.local"
            write_secret(env_file, "GEMINI_API_KEY", "gemini-secret")

            self.assertIn('GEMINI_API_KEY="gemini-secret"', env_file.read_text(encoding="utf-8"))
            mode = stat.S_IMODE(env_file.stat().st_mode)
            self.assertEqual(mode, stat.S_IRUSR | stat.S_IWUSR)

    def test_rejects_invalid_key_name(self) -> None:
        with self.assertRaises(SecretWriteError):
            update_env_text("", "openai-api-key", "secret")

    def test_rejects_multiline_secret(self) -> None:
        with self.assertRaises(SecretWriteError):
            update_env_text("", "OPENAI_API_KEY", "line1\nline2")


if __name__ == "__main__":
    unittest.main()
