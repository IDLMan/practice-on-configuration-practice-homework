"""Tests for the initial parser and command-line conversion."""

import unittest

from src.errors import ConfigError
from src.translator import translate


class BasicTests(unittest.TestCase):
    """Check numeric constants and syntax errors."""

    def test_octal_numbers(self) -> None:
        """Convert lower-case and upper-case octal prefixes."""
        self.assertEqual(translate("A = 0o10\nB = 0O17"), {
            "A": 8, "B": 15,
        })

    def test_zero_and_large_number(self) -> None:
        """Support zero and arbitrary-size octal integers."""
        self.assertEqual(translate("ZERO = 0o0\nMAX = 0o777"), {
            "ZERO": 0, "MAX": 511,
        })

    def test_underscored_names(self) -> None:
        """Accept legal identifiers with underscores and digits."""
        self.assertEqual(translate("_A_01 = 0o2"), {"_A_01": 2})

    def test_comment(self) -> None:
        """Ignore a multiline comment containing invalid tokens."""
        self.assertEqual(translate("%{ nonsense @@@\n<?> %}\nX = 0o3"), {
            "X": 3,
        })

    def test_empty_document(self) -> None:
        """Produce an empty JSON object for empty input."""
        self.assertEqual(translate("   \n"), {})

    def test_lower_case_name_is_invalid(self) -> None:
        """Reject names that begin with lower-case letters."""
        with self.assertRaisesRegex(ConfigError, "строка 1"):
            translate("wrong = 0o1")

    def test_invalid_octal_digit(self) -> None:
        """Reject the digit eight in an octal literal."""
        with self.assertRaises(ConfigError):
            translate("A = 0o18")

    def test_decimal_number_is_invalid(self) -> None:
        """Reject ordinary decimal syntax instead of guessing its base."""
        with self.assertRaises(ConfigError):
            translate("A = 17")

    def test_missing_value(self) -> None:
        """Reject incomplete declarations."""
        with self.assertRaises(ConfigError):
            translate("A =")

    def test_duplicate_definition(self) -> None:
        """Prevent a later declaration from silently overwriting one."""
        with self.assertRaisesRegex(ConfigError, "Повторное объявление"):
            translate("A = 0o1\nA = 0o2")

    def test_unclosed_comment(self) -> None:
        """Reject an unterminated multiline comment."""
        with self.assertRaises(ConfigError):
            translate("%{ comment\nA = 0o1")


if __name__ == "__main__":
    unittest.main()
