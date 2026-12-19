<table>
  <tr>
    <td valign="middle">
      <img src="https://raw.githubusercontent.com/wispsy/parse-toml/main/docs/assets/parse-toml-avatar.png" width="75" alt="parse-toml mark" />
    </td>
    <td valign="middle">
      <h1>parse-toml</h1>
      <a href="https://github.com/wispsy/parse-toml/actions/workflows/checks.yaml"><img src="https://img.shields.io/badge/CI%20%F0%9F%8D%91-private-blue" alt="CI 🍑 | private" /></a>
      <a href="https://pypi.org/project/parse-toml/"><img src="https://img.shields.io/pypi/v/parse-toml" alt="pypi | version" /></a>
      <a href="#quickstart"><img src="https://img.shields.io/badge/python-3.14%2B-blue" alt="python | 3.14+" /></a>
    </td>
  </tr>
</table>


`parse-toml` is a typed, bounded TOML 1.0 parser for Python 3.14 and newer.
It uses Python's standard-library `tomllib`, has no runtime dependencies, and
preserves the original source alongside the parsed value.

## Quickstart

```sh
python -m pip install parse-toml
```

In a compatible [Evok](https://github.com/wispsy/evok) project:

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

## Development

See [verification](https://github.com/wispsy/parse-toml/blob/main/docs/releasing.md#verification) for the manual checks.
