"""Tests for compile-time constants and references."""

import unittest

from src.errors import ConfigError
from src.translator import translate


class ReferenceTests(unittest.TestCase):
    """Verify references in all supported nesting positions."""

    def test_numeric_reference(self) -> None:
        """Resolve references to scalar octal constants."""
        self.assertEqual(translate("A=0o10 B=.{A}."), {"A": 8, "B": 8})

    def test_list_reference(self) -> None:
        """Copy an array into a constant reference."""
        self.assertEqual(translate("A=(list 0o1) B=.{A}."), {
            "A": [1], "B": [1],
        })

    def test_mapping_reference(self) -> None:
        """Resolve dictionary constants as ordinary objects."""
        self.assertEqual(translate("A=[B=>0o2] C=.{A}."), {
            "A": {"B": 2}, "C": {"B": 2},
        })

    def test_nested_reference_in_array(self) -> None:
        """Use constants within nested arrays."""
        self.assertEqual(translate("A=0o3 B=(list (list .{A}.))"), {
            "A": 3, "B": [[3]],
        })

    def test_nested_reference_in_mapping(self) -> None:
        """Use constants inside nested dictionary entries."""
        self.assertEqual(translate("A=0o3 B=[X=>[Y=>.{A}.]]"), {
            "A": 3, "B": {"X": {"Y": 3}},
        })

    def test_forward_reference(self) -> None:
        """Permit constants declared later in the input."""
        self.assertEqual(translate("FIRST=.{LATER}. LATER=0o7"), {
            "FIRST": 7, "LATER": 7,
        })

    def test_chain_of_references(self) -> None:
        """Resolve a chain longer than one reference."""
        self.assertEqual(translate("A=.{B}. B=.{C}. C=0o5"), {
            "A": 5, "B": 5, "C": 5,
        })

    def test_missing_reference(self) -> None:
        """Report references to undeclared names."""
        with self.assertRaisesRegex(ConfigError, "Неизвестная"):
            translate("A=.{NO_NAME}.")

    def test_direct_cycle(self) -> None:
        """Reject constants that reference themselves."""
        with self.assertRaisesRegex(ConfigError, "Циклическая"):
            translate("A=.{A}.")

    def test_indirect_cycle(self) -> None:
        """Reject mutual references, even through nested arrays."""
        with self.assertRaisesRegex(ConfigError, "Циклическая"):
            translate("A=(list .{B}.) B=[X=>.{A}.]")

    def test_invalid_reference_syntax(self) -> None:
        """Require both periods and braces in references."""
        with self.assertRaises(ConfigError):
            translate("A=0o1 B={A}")

    def test_invalid_reference_name(self) -> None:
        """Apply the same identifier restriction to references."""
        with self.assertRaises(ConfigError):
            translate("A=.{bad_name}.")


if __name__ == "__main__":
    unittest.main()
