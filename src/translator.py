"""Resolve constants and produce JSON-compatible Python values."""

from copy import deepcopy

from .errors import ConfigError
from .model import MappingValue, Reference
from .parser import parse_document


def resolve_name(
    name: str, definitions: dict, cache: dict, visiting: set
) -> object:
    """Resolve a named constant with cycle detection and memoization."""
    if name in cache:
        return deepcopy(cache[name])
    if name not in definitions:
        raise ConfigError(f"Неизвестная константа: {name}")
    if name in visiting:
        raise ConfigError(f"Циклическая ссылка на константу: {name}")
    visiting.add(name)
    value = resolve_value(definitions[name], definitions, cache, visiting)
    visiting.remove(name)
    cache[name] = value
    return deepcopy(value)


def resolve_mapping(
    mapping: MappingValue, definitions: dict, cache: dict,
    visiting: set,
) -> dict:
    """Evaluate every dictionary key and detect duplicate fields."""
    result: dict[str, object] = {}
    for name, child in mapping.entries:
        if name in result:
            raise ConfigError(f"Повторный ключ словаря: {name}")
        result[name] = resolve_value(child, definitions, cache, visiting)
    return result


def resolve_value(
    value: object, definitions: dict, cache: dict, visiting: set
) -> object:
    """Evaluate one literal, list, dictionary or constant reference."""
    if isinstance(value, Reference):
        return resolve_name(value.name, definitions, cache, visiting)
    if isinstance(value, list):
        return [
            resolve_value(item, definitions, cache, visiting)
            for item in value
        ]
    if isinstance(value, MappingValue):
        return resolve_mapping(value, definitions, cache, visiting)
    return value


def translate(source: str) -> dict[str, object]:
    """Translate configuration text with forward references supported."""
    definitions: dict[str, object] = {}
    for declaration in parse_document(source):
        if declaration.name in definitions:
            raise ConfigError(
                f"Повторное объявление {declaration.name}: "
                f"строка {declaration.line}"
            )
        definitions[declaration.name] = declaration.value
    cache: dict[str, object] = {}
    return {
        name: resolve_name(name, definitions, cache, set())
        for name in definitions
    }
