from __future__ import annotations

import io
import unittest
from contextlib import redirect_stdout

from deepseek_agent_gateway.cli import main


class CliTests(unittest.TestCase):
    def test_version(self) -> None:
        stdout = io.StringIO()
        with redirect_stdout(stdout):
            code = main(["version"])
        self.assertEqual(code, 0)
        self.assertIn("0.1.0", stdout.getvalue())

    def test_doctor_without_key(self) -> None:
        stdout = io.StringIO()
        with redirect_stdout(stdout):
            code = main(["doctor", "--host", "127.0.0.1", "--port", "8787"])
        self.assertEqual(code, 0)
        self.assertIn("DeepSeek API key: missing", stdout.getvalue())

    def test_config_prints_openai_compatible_values(self) -> None:
        stdout = io.StringIO()
        with redirect_stdout(stdout):
            code = main(["config", "--gateway-token", "abc", "--port", "9999"])
        self.assertEqual(code, 0)
        output = stdout.getvalue()
        self.assertIn("OPENAI_BASE_URL=http://127.0.0.1:9999/v1", output)
        self.assertIn("OPENAI_API_KEY=abc", output)


if __name__ == "__main__":
    unittest.main()
