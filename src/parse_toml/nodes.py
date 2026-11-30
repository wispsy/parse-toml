"""Public result types for TOML parsing."""

from dataclasses import dataclass
from datetime import date, datetime, time
from typing import TypeAlias

TomlValue: TypeAlias = (
    str
    | int
    | float
    | bool
    | date
    | datetime
    | time
    | list["TomlValue"]
    | dict[str, "TomlValue"]
)


@dataclass(frozen=True, slots=True)
class SourceSpan:
    """A half-open range in the original source, measured in code points."""

    start: int
    end: int
    line: int
    column: int
    end_line: int
    end_column: int


@dataclass(frozen=True, slots=True)
class Document:
    """Parsed value together with the exact source that produced it."""

    value: dict[str, TomlValue]
    source: str
    span: SourceSpan

    def to_toml(self) -> str:
        """Return the original source without normalizing or re-serializing it."""
        return self.source
