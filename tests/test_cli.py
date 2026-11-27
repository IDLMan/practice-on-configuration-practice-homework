"""End-to-end tests for standard input, JSON output and failures."""

import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]


def run_cli(source: str, output: Path) -> subprocess.CompletedProcess:
    """Launch the same command that a user runs in a terminal."""
    return subprocess.run(
        [sys.executable, "-m", "src.main", "--output", str(output)],
        input=source, text=True, capture_output=True,
        cwd=ROOT, timeout=10, encoding="utf-8",
        env={**os.environ, "PYTHONIOENCODING": "utf-8"},
        check=False,
    )


class CliTests(unittest.TestCase):
    """Verify real command-line behavior and supplied examples."""

    def test_writes_json_file(self) -> None:
        """Write translated integers to a requested output file."""
        with tempfile.TemporaryDirectory() as folder:
            output = Path(folder) / "subdir" / "result.json"
            process = run_cli("VALUE=0o17", output)
            self.assertEqual(process.returncode, 0, process.stderr)
            self.assertEqual(json.loads(output.read_text()), {
                "VALUE": 15,
            })

    def test_returns_error_for_invalid_syntax(self) -> None:
        """Reject incorrect language input without generating a file."""
        with tempfile.TemporaryDirectory() as folder:
            output = Path(folder) / "invalid.json"
            process = run_cli("BAD = 0o8", output)
            self.assertNotEqual(process.returncode, 0)
            self.assertIn("Синтаксическая ошибка", process.stderr)
            self.assertFalse(output.exists())

    def test_returns_error_for_undefined_name(self) -> None:
        """Reject references to unavailable constants."""
        with tempfile.TemporaryDirectory() as folder:
            output = Path(folder) / "missing.json"
            process = run_cli("A = .{UNKNOWN}.", output)
            self.assertNotEqual(process.returncode, 0)
            self.assertIn("Неизвестная", process.stderr)
            self.assertFalse(output.exists())

    def test_returns_error_for_cycle(self) -> None:
        """Reject cycles without creating a partial output file."""
        with tempfile.TemporaryDirectory() as folder:
            output = Path(folder) / "cycle.json"
            process = run_cli("A=.{B}. B=.{A}.", output)
            self.assertNotEqual(process.returncode, 0)
            self.assertFalse(output.exists())

    def test_requires_output_option(self) -> None:
        """Require a destination path rather than printing JSON."""
        process = subprocess.run(
            [sys.executable, "-m", "src.main"], input="A=0o1",
            text=True, capture_output=True, cwd=ROOT,
            timeout=10, encoding="utf-8",
            env={**os.environ, "PYTHONIOENCODING": "utf-8"},
            check=False,
        )
        self.assertNotEqual(process.returncode, 0)
        self.assertIn("--output", process.stderr)

    def test_network_example(self) -> None:
        """Match the expected JSON for a network configuration."""
        self.check_example("network")

    def test_warehouse_example(self) -> None:
        """Match the expected JSON for an inventory configuration."""
        self.check_example("warehouse")

    def check_example(self, name: str) -> None:
        """Run a shipped sample and compare it with its JSON reference."""
        source = (ROOT / "examples" / f"{name}.cfg").read_text(
            encoding="utf-8"
        )
        expected = json.loads((
            ROOT / "examples" / f"{name}.expected.json"
        ).read_text(encoding="utf-8"))
        with tempfile.TemporaryDirectory() as folder:
            output = Path(folder) / "result.json"
            process = run_cli(source, output)
            self.assertEqual(process.returncode, 0, process.stderr)
            self.assertEqual(json.loads(output.read_text()), expected)


if __name__ == "__main__":
    unittest.main()
