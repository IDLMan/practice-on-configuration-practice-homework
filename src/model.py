"""Structured nodes produced by the configuration parser."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Declaration:
    """One named constant with source location information."""

    name: str
    value: object
    line: int
    column: int


@dataclass(frozen=True)
class MappingValue:
    """Keep dictionary entries until duplicate names are checked."""

    entries: tuple[tuple[str, object], ...]


@dataclass(frozen=True)
class Reference:
    """A constant name used within an expression."""

    name: str
    line: int
    column: int
