"""Mechanical checks for the repository formatting requirements."""

import ast
from pathlib import Path
import re
import tokenize
import unittest


ROOT = Path(__file__).resolve().parents[1]
MAX_FILE_LINES = 1000
MAX_LINE_WIDTH = 80
MAX_FUNCTION_LINES = 40
MAX_PARAMETERS = 7
MAX_COMPLEXITY = 10
SNAKE_CASE = re.compile(r"^[a-z_][a-z0-9_]*$")
UPPER_CASE = re.compile(r"^[A-Z][A-Z0-9_]*$")


def python_files() -> list[Path]:
    """Return source files and tests without generated caches."""
    return sorted(ROOT.glob("src/**/*.py")) + sorted(
        ROOT.glob("tests/**/*.py")
    )


def complexity(node: ast.FunctionDef) -> int:
    """Estimate complexity using the AST's branching constructs."""
    score = 1
    for part in ast.walk(node):
        if isinstance(part, (
            ast.If, ast.For, ast.While, ast.IfExp, ast.ExceptHandler,
        )):
            score += 1
        if isinstance(part, ast.BoolOp):
            score += len(part.values) - 1
        if isinstance(part, ast.comprehension):
            score += 1 + len(part.ifs)
    return score


class QualityTests(unittest.TestCase):
    """Protect naming, line limits and repository structure."""

    def test_structure(self) -> None:
        """Check source, documentation, tests, and launch files."""
        required = (
            "README.md", ".gitignore", "src", "tests",
            "run.bat", "run.sh", "requirements.txt",
        )
        for item in required:
            with self.subTest(item=item):
                self.assertTrue((ROOT / item).exists())

    def test_file_limits(self) -> None:
        """Keep Python files within length and size limits."""
        for path in python_files():
            lines = path.read_text(encoding="utf-8").splitlines()
            with self.subTest(path=path.name):
                self.assertLessEqual(len(lines), MAX_FILE_LINES)
                self.assertTrue(all(
                    len(line) <= MAX_LINE_WIDTH for line in lines
                ))

    def test_function_rules(self) -> None:
        """Check function names, docstrings, size and complexity."""
        for path in python_files():
            tree = ast.parse(path.read_text(encoding="utf-8"))
            for node in ast.walk(tree):
                if isinstance(node, ast.FunctionDef):
                    with self.subTest(path=path.name, name=node.name):
                        self.assertRegex(node.name, SNAKE_CASE)
                        self.assertIsNotNone(ast.get_docstring(node))
                        self.assertLessEqual(
                            node.end_lineno - node.lineno + 1,
                            MAX_FUNCTION_LINES,
                        )
                        self.assertLessEqual(
                            len(node.args.args), MAX_PARAMETERS
                        )
                        self.assertLessEqual(
                            complexity(node), MAX_COMPLEXITY
                        )

    def test_variable_and_alias_names(self) -> None:
        """Keep variables and explicit import aliases PEP 8 compliant."""
        for path in python_files():
            tree = ast.parse(path.read_text(encoding="utf-8"))
            for node in ast.walk(tree):
                if isinstance(node, ast.Name) and isinstance(
                    node.ctx, ast.Store
                ):
                    with self.subTest(path=path.name, name=node.id):
                        self.assertTrue(
                            SNAKE_CASE.fullmatch(node.id)
                            or UPPER_CASE.fullmatch(node.id)
                        )
                if isinstance(node, ast.alias) and node.asname:
                    with self.subTest(path=path.name, alias=node.asname):
                        self.assertRegex(node.asname, SNAKE_CASE)

    def test_no_magic_comparison_numbers(self) -> None:
        """Reject unexplained numeric values in comparisons."""
        for path in python_files():
            tree = ast.parse(path.read_text(encoding="utf-8"))
            for node in ast.walk(tree):
                if isinstance(node, ast.Compare):
                    for part in (node.left, *node.comparators):
                        if isinstance(part, ast.Constant) and isinstance(
                            part.value, (int, float)
                        ):
                            self.assertIn(part.value, (0, 1))

    def test_no_source_comments(self) -> None:
        """Prefer module and function docstrings to inline comments."""
        for path in python_files():
            with path.open("rb") as source:
                for token in tokenize.tokenize(source.readline):
                    with self.subTest(path=path.name, line=token.start):
                        self.assertNotEqual(token.type, tokenize.COMMENT)


if __name__ == "__main__":
    unittest.main()
