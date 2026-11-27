"""Parse configuration text with the specialized Lark parser."""

from lark import Lark, Transformer, UnexpectedInput

from .errors import ConfigError
from .grammar import GRAMMAR
from .model import Declaration


class ConfigTransformer(Transformer):
    """Convert a Lark syntax tree into typed declarations."""

    def start(self, items: list) -> list[Declaration]:
        """Collect declarations in the same order as the input."""
        return list(items)

    def declaration(self, items: list) -> Declaration:
        """Preserve a constant's name and position."""
        name, value = items
        return Declaration(str(name), value, name.line, name.column)

    def array(self, items: list) -> list:
        """Keep nested array entries in order."""
        return list(items)

    def number(self, items: list) -> int:
        """Convert an octal literal to an integer."""
        return int(str(items[0])[2:], 8)


_parser = Lark(GRAMMAR, start="start", parser="lalr")


def parse_document(source: str) -> list[Declaration]:
    """Parse a document and report syntax errors with locations."""
    try:
        tree = _parser.parse(source)
    except UnexpectedInput as error:
        line = error.line or 1
        column = error.column or 1
        message = f"Синтаксическая ошибка: строка {line}, столбец {column}"
        context = error.get_context(source, span=30).rstrip()
        raise ConfigError(f"{message}\n{context}") from error
    return ConfigTransformer().transform(tree)
