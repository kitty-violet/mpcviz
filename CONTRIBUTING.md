# Contributing to MPCViz

Thanks for helping improve MPCViz. This project focuses on local, offline MPC/NMPC log visualization for Python 3.11+ using Dash and Plotly.

## Development Setup

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -U pip
python -m pip install -e ".[dev]"
```

On Windows PowerShell:

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -U pip
python -m pip install -e ".[dev]"
```

## Contribution Areas

- Dash and Plotly views for MPC/NMPC time-series exploration.
- JSONL, CSV, and NPZ log importers.
- Report export and reproducible snapshots.
- Documentation, examples, and schema notes.
- Tests for parsing, validation, plotting transforms, and export behavior.

## Safety and Scope Requirements

MPCViz is an offline visualization and reporting tool. Contributions must preserve this boundary:

- Do not add hardware control, actuator commands, or real-time control loops.
- Do not make safety claims based only on visualization output.
- Do not require network services for ordinary local analysis.
- Treat input logs as untrusted data.

## Pull Request Checklist

- Keep changes focused and documented.
- Add or update tests for behavior changes.
- Update README or docs when user-facing behavior changes.
- Note input schema changes in docs/data-formats.md.
- Confirm Python 3.11 compatibility.
- Avoid committing generated reports unless they are intentional fixtures.

## Code Style

Follow the style configured in the repository:

```bash
python -m pytest -q
python -m ruff check .
```

Prefer small typed functions, clear validation errors, and deterministic transformations that can be tested without launching the Dash UI.
