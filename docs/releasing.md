# Releasing

Releases are published to PyPI from a version tag. The release workflow checks
the test suite and distributions, verifies that the tag matches the package
version, and requires the tagged commit to be reachable from `main` before
publishing.

## One-time PyPI setup

Before the first release, configure a PyPI Trusted Publisher for this project:

- PyPI project: `parse-toml`
- GitHub owner: `wispsy`
- GitHub repository: `parse-toml`
- Workflow: `release.yaml`
- GitHub environment: `pypi`

Create the `pypi` environment in the repository's GitHub Actions environment
settings if it does not already exist. The workflow uses PyPI Trusted
Publishing via GitHub's OIDC identity token; no PyPI API token is needed.

## Publishing a release

After the release commit is merged to `main`, create and push a tag matching
the version in `pyproject.toml`. For example, version `0.1.0` uses the tag
`v0.1.0`. A tag with a different version or a commit not reachable from
`main` fails release checks and is not published.
