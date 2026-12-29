# Parser and source contract

`parse(source, options=ParseOptions())` parses one TOML 1.0 document and
returns a `Document` containing its Python value, the exact original source,
and a half-open code-point `SourceSpan`. `Document.to_toml()` returns that
original source; it does not serialize modified Python values. `loads()` is a
convenience that returns only the converted value.

The implementation delegates TOML syntax and value conversion to Python's
standard-library `tomllib`. TOML strings, booleans, integers, floats, local
dates, local times, local datetimes, offset datetimes, arrays, and tables map
to `str`, `bool`, `int`, `float`, `datetime.date`, `datetime.time`,
`datetime.datetime`, `list`, and string-keyed `dict` values, respectively.

## Errors and limits

Malformed input raises `ParseError`, which exposes `message`, `line`,
`column`, `code`, and `position`. Syntax errors retain the location reported
by `tomllib` with a code-point offset into the original source, including
CRLF line endings. Line and column are one-based. Diagnostic wording follows
the Python version's parser. Resource-limit errors use the location where the
limit was reached when available. No partial document is returned.

`ParseOptions` is immutable and configures limits for each call:

| Limit | Default |
| --- | ---: |
| Source characters | 1,000,000 |
| Parsed values and containers | 100,000 |
| Container nesting depth | 64 |

TOML parsing is local and data-only. This package does not read files, access
the network, construct application objects, or invoke callbacks. Python 3.12
or newer is required.
