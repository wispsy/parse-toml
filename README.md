# parse-toml

`parse-toml` is a typed, bounded TOML 1.0 parser for Python 3.14 and newer.
It uses Python's standard-library `tomllib`, has no runtime dependencies, and
preserves the original source alongside the parsed value.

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

See [the API and supported syntax](docs/api.md) for TOML value types, resource
limits, and error behavior.

See [the release guide](docs/releasing.md) for PyPI Trusted Publishing setup
and release instructions.

## Development

```sh
uv sync --locked
uv run --frozen python -m pytest
uv run --frozen python scripts/check_distribution.py --output-dir dist
```

The test and distribution checks also run in GitHub Actions on Python 3.14.
