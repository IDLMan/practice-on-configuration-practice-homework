"""Evaluate parsed constants and build JSON-compatible values."""

from .errors import ConfigError
from .parser import parse_document


def translate(source: str) -> dict[str, object]:
    """Translate declarations to a dictionary of constant values."""
    result: dict[str, object] = {}
    for declaration in parse_document(source):
        if declaration.name in result:
            raise ConfigError(
                f"Повторное объявление {declaration.name}: "
                f"строка {declaration.line}"
            )
        result[declaration.name] = declaration.value
    return result
