"""Tests for the list notation introduced in stage two."""

import unittest

from src.errors import ConfigError
from src.translator import translate


class ArrayTests(unittest.TestCase):
    """Check list parsing, recursion and invalid notation."""

    def test_empty_list(self) -> None:
        """Represent an empty array without exceptions."""
        self.assertEqual(translate("A = (list)"), {"A": []})

    def test_number_list(self) -> None:
        """Read whitespace-delimited octal elements."""
        self.assertEqual(translate("A = (list 0o2 0O10 0o17)"), {
            "A": [2, 8, 15],
        })

    def test_nested_lists(self) -> None:
        """Process arbitrarily nested array expressions."""
        self.assertEqual(translate("A = (list (list 0o1) (list 0o2))"), {
            "A": [[1], [2]],
        })

    def test_adjacent_lists(self) -> None:
        """Parse separate declarations without separators between them."""
        self.assertEqual(translate("A=(list 0o1) B=(list 0o2)"), {
            "A": [1], "B": [2],
        })

    def test_list_comment(self) -> None:
        """Ignore a multiline comment within an array."""
        self.assertEqual(translate("A=(list 0o1 %{ skip %} 0o2)"), {
            "A": [1, 2],
        })

    def test_missing_closing_bracket(self) -> None:
        """Report malformed arrays as syntax errors."""
        with self.assertRaises(ConfigError):
            translate("A = (list 0o1")

    def test_comma_is_not_a_separator(self) -> None:
        """Reject comma-separated list syntax not in the assignment."""
        with self.assertRaises(ConfigError):
            translate("A = (list 0o1, 0o2)")


if __name__ == "__main__":
    unittest.main()
