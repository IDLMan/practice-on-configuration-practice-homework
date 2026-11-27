"""Tests for dictionaries and nested compound values."""

import unittest

from src.errors import ConfigError
from src.translator import translate


class MappingTests(unittest.TestCase):
    """Check dictionary syntax and recursive conversion."""

    def test_empty_mapping(self) -> None:
        """Allow a dictionary without entries."""
        self.assertEqual(translate("A = []"), {"A": {}})

    def test_single_pair(self) -> None:
        """Convert a simple dictionary to a JSON object."""
        self.assertEqual(translate("A = [B => 0o10]"), {
            "A": {"B": 8},
        })

    def test_multiple_pairs(self) -> None:
        """Separate consecutive entries with commas."""
        self.assertEqual(translate("A = [X => 0o1, Y => 0o2]"), {
            "A": {"X": 1, "Y": 2},
        })

    def test_trailing_comma(self) -> None:
        """Accept the trailing comma shown in the assignment example."""
        self.assertEqual(translate("A = [B => 0o7,]"), {
            "A": {"B": 7},
        })

    def test_array_inside_mapping(self) -> None:
        """Handle arrays used as dictionary field values."""
        self.assertEqual(translate("A = [B => (list 0o1 0o2)]"), {
            "A": {"B": [1, 2]},
        })

    def test_mapping_inside_array(self) -> None:
        """Handle dictionaries used as elements of arrays."""
        self.assertEqual(translate("A = (list [B => 0o3])"), {
            "A": [{"B": 3}],
        })

    def test_nested_mapping(self) -> None:
        """Handle dictionaries nested through multiple levels."""
        self.assertEqual(translate("A = [B => [C => 0o5]]"), {
            "A": {"B": {"C": 5}},
        })

    def test_duplicate_mapping_key(self) -> None:
        """Reject duplicate keys in the same nested dictionary."""
        with self.assertRaisesRegex(ConfigError, "Повторный ключ"):
            translate("A = [B => 0o1, B => 0o2]")

    def test_lower_case_mapping_key(self) -> None:
        """Reject dictionary keys that do not match the identifier rule."""
        with self.assertRaises(ConfigError):
            translate("A = [bad => 0o1]")

    def test_missing_comma(self) -> None:
        """Reject adjacent mapping entries without their separator."""
        with self.assertRaises(ConfigError):
            translate("A = [B => 0o1 C => 0o2]")

    def test_no_equals_in_mapping(self) -> None:
        """Reject equals in place of the required double-arrow."""
        with self.assertRaises(ConfigError):
            translate("A = [B = 0o1]")


if __name__ == "__main__":
    unittest.main()
