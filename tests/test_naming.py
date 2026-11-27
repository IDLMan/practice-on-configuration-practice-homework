"""Check PEP 8 identifier conventions in the Python source tree."""

import ast
from pathlib import Path
import re
import unittest


ROOT = Path(__file__).resolve().parents[1]
SNAKE_CASE = re.compile(r"^[a-z_][a-z0-9_]*$")
CLASS_NAME = re.compile(r"^_?[A-Z][A-Za-z0-9]*$")
UPPER_CASE = re.compile(r"^[A-Z_][A-Z0-9_]*$")


def source_files() -> list[Path]:
    """Return the Python modules implementing the translator."""
    return sorted((ROOT / "src").rglob("*.py"))


class NamingTests(unittest.TestCase):
    """Apply PEP 8 naming rules to each kind of Python identifier."""

    def test_module_names(self) -> None:
        """Use lower-case module names with optional underscores."""
        for path in source_files():
            with self.subTest(path=path.name):
                self.assertRegex(path.stem, SNAKE_CASE)

    def test_class_and_function_names(self) -> None:
        """Check CapWords for classes and snake_case for functions."""
        for path in source_files():
            tree = ast.parse(path.read_text(encoding="utf-8"))
            for node in ast.walk(tree):
                with self.subTest(
                    path=path.name, line=getattr(node, "lineno", 0)
                ):
                    if isinstance(node, ast.ClassDef):
                        self.assertRegex(node.name, CLASS_NAME)
                    elif isinstance(node, (ast.FunctionDef,
                                           ast.AsyncFunctionDef)):
                        self.assertRegex(node.name, SNAKE_CASE)

    def test_variable_and_argument_names(self) -> None:
        """Check local names, parameters, and explicit import aliases."""
        for path in source_files():
            tree = ast.parse(path.read_text(encoding="utf-8"))
            for node in ast.walk(tree):
                name = None
                if isinstance(node, ast.Name) and isinstance(
                    node.ctx, ast.Store
                ):
                    name = node.id
                elif isinstance(node, ast.arg):
                    name = node.arg
                elif isinstance(node, ast.alias) and node.asname:
                    name = node.asname
                if name is not None:
                    with self.subTest(path=path.name, name=name):
                        self.assertTrue(
                            SNAKE_CASE.fullmatch(name)
                            or UPPER_CASE.fullmatch(name)
                        )


if __name__ == "__main__":
    unittest.main()
