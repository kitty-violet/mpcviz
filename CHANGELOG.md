# Changelog

All notable changes to MPCViz should be documented in this file.

The format is based on Keep a Changelog, and this project should follow semantic versioning once releases begin.

## Unreleased

### Added

- Initial MPCViz package with `src` layout and `mpcviz` console entry point.
- Dash + Plotly local web app with Trajectory, Constraints, Solver, and Compare tabs.
- JSONL, CSV, and NPZ loaders with Pydantic schema validation.
- Constraint margin, solver, cost, and comparison analysis helpers.
- Markdown and HTML report export.
- Deterministic example logs for JSONL, CSV, NPZ, plus a bad-log fixture.
- Pytest coverage for loaders, schema validation, analysis, figures, reports, and CLI behavior.
- Ruff and GitHub Actions CI configuration.
- Safety, usage, data-format, and report documentation for open-source publishing.
