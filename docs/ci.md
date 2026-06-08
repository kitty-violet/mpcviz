# Continuous Integration

The CI workflow is defined in `.github/workflows/ci.yml`.

Current checks:

- Run on pull requests and pushes to the default branch.
- Use Python 3.11, 3.12, and 3.13.
- Validate that core documentation files exist.
- Install the package in editable mode with development extras.
- Run `python -m ruff check .`.
- Run `python -m pytest`.

Useful future additions:

- Build a wheel and source distribution.
- Run a CLI report-export smoke test.
- Add a small accessibility check for Dash tabs and keyboard navigation.
