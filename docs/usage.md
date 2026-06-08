# Usage

MPCViz is intended to inspect completed MPC and NMPC runs from local log files.

## Typical Workflow

1. Generate or collect a controller log from an MPC/NMPC experiment.
2. Open the log with MPCViz.
3. Select signals such as states, controls, references, constraints, solver status, and objective terms.
4. Inspect trends, constraint activity, infeasibility indicators, and solver timing.
5. Export a report for review.

## Local Application

The application runs as a local Dash server and prints a loopback URL such as `http://127.0.0.1:8050`.

Start with a JSONL log:

```bash
mpcviz examples/linear_mpc_run.jsonl
```

Start with CSV or NPZ:

```bash
python -m mpcviz examples/linear_mpc_run.csv
python -m mpcviz examples/nmpc_run.npz
```

Use a custom host or port:

```bash
mpcviz examples/linear_mpc_run.jsonl --host 127.0.0.1 --port 8060
```

Compare a second run:

```bash
mpcviz examples/linear_mpc_run.jsonl --compare examples/nmpc_run.npz
```

## Validation

Use `inspect` to validate a file and print a console summary without starting Dash:

```bash
mpcviz inspect examples/linear_mpc_run.jsonl
```

Bad logs include the failing line or step in the error message when possible:

```bash
mpcviz inspect examples/bad_missing_u.jsonl
```

## Reports

Export HTML or Markdown reports:

```bash
mpcviz export-report examples/linear_mpc_run.jsonl --out report.html
mpcviz export-report examples/linear_mpc_run.jsonl --out report.md
```

## Offline Expectations

MPCViz should work with local files and local report output. It should not require cloud services for ordinary analysis.
