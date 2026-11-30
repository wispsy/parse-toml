from datetime import date, datetime, time, timezone, timedelta
from pathlib import Path

import pytest

from parse_toml import Document, ParseError, ParseOptions, SourceSpan, TomlValue, loads, parse


FIXTURES = Path(__file__).parent / "fixtures"


def test_document_retains_source_and_parses_standard_types() -> None:
    source = (FIXTURES / "config.toml").read_text()

    document = parse(source)

    assert isinstance(document, Document)
    assert document.value["title"] == "TOML Example"
    owner = document.value["owner"]
    assert isinstance(owner, dict)
    assert owner["name"] == "Tom Preston-Werner"
    assert owner["dob"] == datetime(1979, 5, 27, 7, 32, tzinfo=timezone(timedelta(hours=-8)))
    database = document.value["database"]
    assert isinstance(database, dict)
    assert database["enabled"] is True
    assert database["ports"] == [8000, 8001, 8002]
    assert document.source == source
    assert document.to_toml() == source
    assert document.span == SourceSpan(0, len(source), 1, 1, source.count("\n") + 1, 1)


def test_toml_10_values_and_table_forms() -> None:
    value = loads(
        'quoted."key" = "value"\n'
        "numbers = [+99, 5_349_221, 0xDEAD_BEEF, 0o755, 0b1101]\n"
        "special = [inf, -inf, nan]\n"
        "date = 1979-05-27\n"
        "time = 07:32:00.123\n"
        "local_datetime = 1979-05-27T07:32:00\n"
        'inline = { name = "Ada", active = true }\n'
        "[[products]]\nname = 'Hammer'\n"
        "[[products]]\nname = 'Nail'\n"
    )

    assert value["quoted"] == {"key": "value"}
    assert value["numbers"] == [99, 5_349_221, 0xDEAD_BEEF, 0o755, 0b1101]
    assert value["special"][0] == float("inf")
    assert value["special"][1] == float("-inf")
    assert value["special"][2] != value["special"][2]
    assert value["date"] == date(1979, 5, 27)
    assert value["time"] == time(7, 32, 0, 123000)
    assert value["local_datetime"] == datetime(1979, 5, 27, 7, 32)
    assert value["inline"] == {"name": "Ada", "active": True}
    assert value["products"] == [{"name": "Hammer"}, {"name": "Nail"}]


def test_loads_returns_typed_python_values() -> None:
    value: dict[str, TomlValue] = loads('message = "hello"\ncount = 3\n')

    assert value == {"message": "hello", "count": 3}


@pytest.mark.parametrize(
    "source",
    [
        "answer = 1\nanswer = 2\n",
        "answer = [1, 2\n",
        'answer = "unterminated\n',
        "[table]\nkey = 1\n[table]\nother = 2\n",
        "value = 01\n",
    ],
)
def test_invalid_toml_fails_with_source_location(source: str) -> None:
    with pytest.raises(ParseError) as error:
        parse(source)

    assert error.value.line >= 1
    assert error.value.column >= 1
    assert error.value.code == "invalid-toml"


def test_errors_retain_tomllib_position() -> None:
    with pytest.raises(ParseError) as error:
        parse("good = 1\nbad = [\n")

    assert error.value.line == 3
    assert error.value.column == 1
    assert error.value.position == len("good = 1\nbad = [\n")


def test_resource_limits_are_enforced() -> None:
    with pytest.raises(ParseError, match="character limit") as source_error:
        parse("long = true", options=ParseOptions(max_characters=4))
    assert source_error.value.code == "limit-exceeded"

    with pytest.raises(ParseError, match="node limit") as node_error:
        parse("values = [1, 2]", options=ParseOptions(max_nodes=2))
    assert node_error.value.code == "limit-exceeded"

    with pytest.raises(ParseError, match="nesting limit") as depth_error:
        parse("values = [[[1]]]", options=ParseOptions(max_depth=2))
    assert depth_error.value.code == "limit-exceeded"

    with pytest.raises(ParseError, match="nesting limit"):
        parse("values = [[]]", options=ParseOptions(max_depth=1))

    with pytest.raises(ParseError, match="nesting limit"):
        parse("[first.second.third]\nvalue = 1", options=ParseOptions(max_depth=2))


def test_table_headers_do_not_count_as_value_nesting() -> None:
    assert loads("[table]\nvalue = 1\n", options=ParseOptions(max_depth=1)) == {
        "table": {"value": 1}
    }


def test_empty_document_and_invalid_input_type() -> None:
    assert loads("") == {}
    with pytest.raises(TypeError, match="source must be str"):
        parse(b"key = 1")  # type: ignore[arg-type]


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("max_characters", 0),
        ("max_nodes", 0),
        ("max_depth", 0),
    ],
)
def test_parse_options_require_positive_limits(field: str, value: int) -> None:
    with pytest.raises(ValueError, match=field):
        ParseOptions(**{field: value})
