# Releasing

Releases are published to PyPI only from an explicit release dispatch on a version tag. The release workflow checks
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
the version in `pyproject.toml`. Dispatch **Release** for that tag with
`publish` false to qualify only; dispatch with `publish` true to upload.
Pushing a tag alone does not run a workflow. For example, version `0.1.0` uses the tag
`v0.1.0`. A tag with a different version or a commit not reachable from
`main` fails release checks and is not published.

## Verification

Hosted verification is manual. On GitHub, dispatch **CI 🍑** for the selected
ref; on GitLab, start a branch pipeline from the web UI and play **CI 🍑**.

Locally, use CPython 3.14 and an isolated virtual environment:

```sh
python -m pip install --require-hashes --only-binary=:all: -r .ci/bootstrap.txt
python scripts/verify.py
python scripts/check_distribution.py --output-dir dist
```
