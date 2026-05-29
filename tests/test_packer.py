from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from llm_context_forge.packer import PackOptions, pack_paths
from llm_context_forge.redaction import redact_text
from llm_context_forge.tokenizer import estimate_tokens


class TokenizerTests(unittest.TestCase):
    def test_estimate_tokens_handles_empty_text(self) -> None:
        self.assertEqual(estimate_tokens(""), 0)

    def test_estimate_tokens_counts_non_ascii_more_densely(self) -> None:
        self.assertGreaterEqual(estimate_tokens("你好世界"), 2)


class RedactionTests(unittest.TestCase):
    def test_redacts_common_secret_assignments(self) -> None:
        text = "api_key=super-secret-value\npassword: hunter2"

        redacted = redact_text(text)

        self.assertIn("api_key=[REDACTED]", redacted)
        self.assertIn("password=[REDACTED]", redacted)
        self.assertNotIn("hunter2", redacted)

    def test_redacts_openai_style_keys(self) -> None:
        text = "sk-abcdefghijklmnopqrstuvwxyz123456"

        self.assertEqual(redact_text(text), "sk-[REDACTED]")


class PackerTests(unittest.TestCase):
    def test_pack_paths_includes_text_files(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "README.md").write_text("# Hello\n", encoding="utf-8")

            result = pack_paths([root], PackOptions(max_tokens=1000))

            self.assertEqual(len(result.files), 1)
            self.assertEqual(result.files[0].content, "# Hello\n")

    def test_pack_paths_redacts_by_default(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / ".env").write_text("TOKEN=secret-value\n", encoding="utf-8")

            result = pack_paths([root], PackOptions(max_tokens=1000))

            self.assertEqual(result.files[0].content, "TOKEN=[REDACTED]\n")

    def test_pack_paths_respects_include_patterns(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "keep.py").write_text("print('yes')\n", encoding="utf-8")
            (root / "skip.md").write_text("skip\n", encoding="utf-8")

            result = pack_paths([root], PackOptions(max_tokens=1000, include=("*.py",)))

            self.assertEqual([file.path for file in result.files], [str(root / "keep.py").replace("\\", "/")])

    def test_pack_paths_skips_binary_files(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "image.bin").write_bytes(b"abc\x00def")

            result = pack_paths([root], PackOptions(max_tokens=1000))

            self.assertEqual(result.files, [])
            self.assertEqual(result.skipped[0].reason, "binary or unreadable")

    def test_pack_paths_respects_token_budget(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "large.txt").write_text("x" * 100, encoding="utf-8")

            result = pack_paths([root], PackOptions(max_tokens=1))

            self.assertEqual(result.files, [])
            self.assertEqual(result.skipped[0].reason, "token budget exceeded")


if __name__ == "__main__":
    unittest.main()

