"""Parse configuration text with the specialized Lark parser."""

from lark import Lark, Transformer, UnexpectedInput

from .errors import ConfigError
from .grammar import GRAMMAR
from .model import Declaration, MappingValue, Reference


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

    def mapping(self, items: list) -> MappingValue:
        """Keep dictionary entries in their written order."""
        return MappingValue(tuple(items))

    def entry(self, items: list) -> tuple[str, object]:
        """Create a key-value pair from a dictionary field."""
        return str(items[0]), items[1]

    def reference(self, items: list) -> Reference:
        """Retain the referenced name until semantic resolution."""
        name = items[0]
        return Reference(str(name), name.line, name.column)

    def number(self, items: list) -> int:
        """Convert an octal literal to an integer."""
        return int(str(items[0])[2:], 8)


_parser = Lark(
    GRAMMAR, start="start", parser="lalr", maybe_placeholders=False
)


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
