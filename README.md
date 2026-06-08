# MPCViz

MPCViz is a local, offline visualization tool for Model Predictive Control (MPC) and nonlinear MPC (NMPC) logs. It is intended for engineers and researchers who need to inspect controller behavior after a run, compare trajectories, diagnose constraint activity, and export shareable reports without connecting to hardware or running a live controller.

The project targets Python 3.11+ and uses Dash and Plotly for an interactive browser-based UI.

![MPCViz screenshot](docs/mpcviz-screenshot.png)

## What It Shows

- Actual state, control, output, and reference trajectories.
- Predicted `x_pred` / `u_pred` horizons for a selected step.
- Constraint margin heatmaps with violation markers.
- Solver status counts, iterations, solve time, objective, and cost terms.
- Side-by-side run comparison metrics.
- Markdown or HTML reports for offline review.

## Scope

MPCViz is designed for offline analysis only.

- Load MPC/NMPC run logs from local files.
- Visualize states, controls, references, constraints, objective terms, solver status, and timing metrics.
- Compare multiple runs when compatible signals are available.
- Export reports for review and documentation.
- Run without cloud services or telemetry.

MPCViz is not a real-time controller, supervisory controller, hardware interface, or safety monitor. It must not be used to command physical equipment or make automated safety decisions.

## Supported Data

First-class input formats:

- JSONL: one sample or event per line.
- CSV: tabular time-series data with indexed columns such as `x0`, `u0`, `r0`, plus JSON encoded nested columns.
- NPZ: NumPy arrays with a consistent leading step dimension.

See [docs/data-formats.md](docs/data-formats.md) for the expected schema and compatibility notes.

## Installation

The implementation is expected to support Python 3.11 or newer.

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -U pip
python -m pip install -e .
```

On Windows PowerShell:

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -U pip
python -m pip install -e .
```

For development:

```bash
python -m pip install -e ".[dev]"
```

## Usage

Start the local Dash app:

```bash
mpcviz examples/linear_mpc_run.jsonl
```

The same shortcut works through the module entry point:

```bash
python -m mpcviz examples/linear_mpc_run.csv
```

Validate a log without launching the app:

```bash
mpcviz inspect examples/linear_mpc_run.jsonl
```

Export reports:

```bash
mpcviz export-report examples/linear_mpc_run.jsonl --out report.html
mpcviz export-report examples/linear_mpc_run.jsonl --out report.md
```

Compare two runs:

```bash
mpcviz examples/linear_mpc_run.jsonl --compare examples/nmpc_run.npz
```

MPCViz should start a local Dash application and print the local URL to open in a browser. See [docs/usage.md](docs/usage.md) for the intended user workflow.

## Reports

MPCViz is expected to support report export for offline review. Reports should include enough context to understand the run without requiring access to the original controller, including input file names, selected signals, chart configuration, warnings, and export time.

See [docs/reports.md](docs/reports.md).

## Safety Boundary

MPCViz handles control logs, but it is not control software. It does not validate plant safety, certify controller behavior, or protect hardware. Treat all visualizations and reports as engineering aids that require human review.

See [docs/safety.md](docs/safety.md) for the full safety boundary.

## Development

Development guidance lives in [CONTRIBUTING.md](CONTRIBUTING.md).

```bash
python examples/generate_examples.py
python -m pytest -q
python -m ruff check .
```

## License

MIT. See [LICENSE](LICENSE).
