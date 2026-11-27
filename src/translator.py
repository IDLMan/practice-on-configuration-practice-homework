"""Evaluate parsed constants and build JSON-compatible values."""

from .errors import ConfigError
from .model import MappingValue
from .parser import parse_document


def evaluate(value: object) -> object:
    """Convert typed syntax-tree nodes to plain JSON-compatible data."""
    if isinstance(value, list):
        return [evaluate(entry) for entry in value]
    if isinstance(value, MappingValue):
        result: dict[str, object] = {}
        for name, child in value.entries:
            if name in result:
                raise ConfigError(f"Повторный ключ словаря: {name}")
            result[name] = evaluate(child)
        return result
    return value


def translate(source: str) -> dict[str, object]:
    """Translate declarations to a dictionary of constant values."""
    result: dict[str, object] = {}
    for declaration in parse_document(source):
        if declaration.name in result:
            raise ConfigError(
                f"Повторное объявление {declaration.name}: "
                f"строка {declaration.line}"
            )
        result[declaration.name] = evaluate(declaration.value)
    return result
