# parse-toml

`parse-toml` is a typed, bounded TOML 1.0 parser for Python 3.14 and newer.
It uses Python's standard-library `tomllib`, has no runtime dependencies, and
preserves the original source alongside the parsed value.

## Quickstart

```sh
python -m pip install parse-toml
```

In a compatible [evok](https://github.com/wispsy/evok) project:

```sh
ev add parse-toml
ev install
```

```python
from parse_toml import parse

document = parse('name = "Ada"\nactive = true\n')
print(document.value["name"])  # Ada
print(document.to_toml())      # the original source
```

Use `loads(source)` when only the converted Python value is needed. Invalid
input raises `ParseError` with a message, line, column, and error code. Resource
limits can be adjusted with `ParseOptions`; inputs that exceed a limit do not
produce a partial result.

See [the API and supported syntax](https://github.com/wispsy/parse-toml/blob/main/docs/api.md) for TOML value types, resource
limits, and error behavior.

See [the release guide](https://github.com/wispsy/parse-toml/blob/main/docs/releasing.md) for PyPI Trusted Publishing setup
and release instructions.

