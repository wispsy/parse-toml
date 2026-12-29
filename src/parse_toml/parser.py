"""Bounded TOML 1.0 parsing backed by Python's standard-library tomllib."""

from __future__ import annotations

import re
import tomllib
from dataclasses import dataclass
from typing import NoReturn

from .nodes import Document, SourceSpan, TomlValue


_LOCATION = re.compile(r" \(at line (\d+), column (\d+)\)$")
_EOF_LOCATION = " (at end of document)"


class ParseError(ValueError):
    """Invalid TOML or an exceeded resource limit with a source location."""

    def __init__(
        self,
        message: str,
        line: int,
        column: int,
        code: str = "invalid-toml",
        position: int | None = None,
    ) -> None:
        self.message = message
        self.line = line
        self.column = column
        self.code = code
        self.position = position
        super().__init__(f"{message} at line {line}, column {column}")


@dataclass(frozen=True, slots=True)
class ParseOptions:
    """Resource limits applied to one parse operation."""

    max_characters: int = 1_000_000
    max_nodes: int = 100_000
    max_depth: int = 64

    def __post_init__(self) -> None:
        if self.max_characters < 1:
            raise ValueError("max_characters must be at least 1")
        if self.max_nodes < 1:
            raise ValueError("max_nodes must be at least 1")
        if self.max_depth < 1:
            raise ValueError("max_depth must be at least 1")


def parse(source: str, *, options: ParseOptions = ParseOptions()) -> Document:
    """Parse TOML 1.0 *source* and retain it exactly on the returned document."""
    if not isinstance(source, str):
        raise TypeError("source must be str")
    if len(source) > options.max_characters:
        _raise_limit(
            source,
            0,
            f"source exceeds the {options.max_characters}-character limit",
        )

    _check_container_depth(source, options.max_depth)
    try:
        value = tomllib.loads(source)
    except tomllib.TOMLDecodeError as error:
        raise _syntax_error(source, error) from error
    except RecursionError:
        _raise_limit(source, 0, "document exceeds the parser nesting limit")

    _check_value_limits(source, value, options)
    end_line, end_column = _end_location(source)
    return Document(
        value=value,
        source=source,
        span=SourceSpan(0, len(source), 1, 1, end_line, end_column),
    )


def loads(source: str, *, options: ParseOptions = ParseOptions()) -> dict[str, TomlValue]:
    """Parse *source* and return its Python value."""
    return parse(source, options=options).value


def _syntax_error(source: str, error: tomllib.TOMLDecodeError) -> ParseError:
    # tomllib parses CRLF as LF. Translate its line and column back into
    # a code-point offset in the original source.
    message = str(error)
    if getattr(error, "pos", None) is not None:
        line, column = error.lineno, error.colno
        message = error.msg
    elif match := _LOCATION.search(message):
        line, column = int(match[1]), int(match[2])
        message = message[:match.start()]
    elif message.endswith(_EOF_LOCATION):
        line = source.count("\n") + 1
        column = len(source.rsplit("\n", 1)[-1]) + 1
        message = message.removesuffix(_EOF_LOCATION)
    else:
        line, column = 1, 1
    line_start = 0
    for _ in range(line - 1):
        line_start = source.index("\n", line_start) + 1
    return ParseError(message, line, column, position=line_start + column - 1)


def _check_value_limits(
    source: str,
    value: dict[str, TomlValue],
    options: ParseOptions,
) -> None:
    nodes = 0
    pending: list[tuple[TomlValue, int]] = [(value, 0)]
    while pending:
        current, depth = pending.pop()
        nodes += 1
        if nodes > options.max_nodes:
            _raise_limit(
                source,
                0,
                f"document exceeds the {options.max_nodes}-node limit",
            )
        if isinstance(current, dict):
            if depth > options.max_depth:
                _raise_limit(
                    source,
                    0,
                    f"document exceeds the {options.max_depth}-level nesting limit",
                )
            pending.extend((child, depth + 1) for child in current.values())
        elif isinstance(current, list):
            if depth > options.max_depth:
                _raise_limit(
                    source,
                    0,
                    f"document exceeds the {options.max_depth}-level nesting limit",
                )
            pending.extend((child, depth + 1) for child in current)


def _check_container_depth(source: str, max_depth: int) -> None:
    depth = 0
    quote: str | None = None
    at_line_start = True
    index = 0

    while index < len(source):
        char = source[index]
        if quote is not None:
            if quote in {'"""', "'''"}:
                if quote == '"""' and char == "\\":
                    index += 2
                    continue
                if source.startswith(quote, index):
                    quote = None
                    index += 3
                    continue
            else:
                if quote == '"' and char == "\\":
                    index += 2
                    continue
                if char == quote:
                    quote = None
            at_line_start = char in "\r\n"
            index += 1
            continue

        if char in " \t" and at_line_start:
            index += 1
            continue
        if char in "\r\n":
            at_line_start = True
            index += 1
            continue
        if at_line_start and char == "[" and depth == 0:
            header_end = _table_header_end(source, index)
            if header_end is not None:
                index = header_end
                at_line_start = False
                continue
        at_line_start = False

        if char == "#":
            newline = min(
                (position for position in (source.find("\n", index), source.find("\r", index)) if position >= 0),
                default=len(source),
            )
            index = newline
            continue
        if char in "\"'":
            delimiter = char * 3
            if source.startswith(delimiter, index):
                quote = delimiter
                index += 3
            else:
                quote = char
                index += 1
            continue
        if char in "[{":
            depth += 1
            if depth > max_depth:
                _raise_limit(
                    source,
                    index,
                    f"document exceeds the {max_depth}-level nesting limit",
                )
        elif char in "]}" and depth:
            depth -= 1
        index += 1


def _table_header_end(source: str, start: int) -> int | None:
    double = source.startswith("[[", start)
    closing = "]]" if double else "]"
    index = start + (2 if double else 1)
    quote: str | None = None
    while index < len(source) and source[index] not in "\r\n":
        char = source[index]
        if quote is not None:
            if quote == '"' and char == "\\":
                index += 2
                continue
            if char == quote:
                quote = None
        elif char in "\"'":
            quote = char
        elif source.startswith(closing, index):
            end = index + len(closing)
            line_end = min(
                (position for position in (source.find("\n", end), source.find("\r", end)) if position >= 0),
                default=len(source),
            )
            tail = source[end:line_end]
            if tail.strip() == "" or tail.lstrip().startswith("#"):
                return end
            return None
        index += 1
    return None


def _raise_limit(source: str, position: int, message: str) -> NoReturn:
    line, column = _line_column(source, position)
    raise ParseError(message, line, column, "limit-exceeded", position)


def _line_column(source: str, position: int) -> tuple[int, int]:
    prefix = source[:position]
    last_newline = max(prefix.rfind("\n"), prefix.rfind("\r"))
    return prefix.count("\n") + prefix.count("\r") - prefix.count("\r\n") + 1, position - last_newline


def _end_location(source: str) -> tuple[int, int]:
    return _line_column(source, len(source))
