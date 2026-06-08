# Data Formats

MPCViz supports JSONL, CSV, and NPZ logs. Input readers validate files carefully and provide actionable errors when required fields are missing or shapes do not match.

## Shared Concepts

Every step must include:

- `t`: sample time in seconds or a monotonic timestamp.
- `x`: measured or estimated state vector.
- `u`: applied control vector.

Optional fields:

- `y`: measured output vector.
- `r`: reference vector.
- `x_pred`: predicted state horizon, shaped `horizon x x_dim`.
- `u_pred`: predicted control horizon, shaped `horizon x u_dim`.
- `constraint_margin`: scalar, vector, or matrix of margins. Negative values are violations.
- `cost`: total stage or solver cost.
- `cost_terms`: object mapping term names to numeric values.
- `solver_status`: solver status, convergence flag, or termination reason.
- `solver_iter`: per-step solver iterations.
- `solve_time_ms`: per-step solve duration in milliseconds.
- `solver_status`: solver status, convergence flag, or termination reason.
- `objective`: objective value.

Signal names and units should be included when available.

## JSONL

Each line contains one JSON object representing one solver step. A leading metadata line is optional when it has the form `{"metadata": {...}}`.

```json
{"t": 0.0, "x": [0.0, 1.0], "u": [0.2], "r": [1.0, 0.0], "solver_status": "solved", "solve_time_ms": 1.2}
```

JSONL is suitable for streaming logs that are later analyzed offline.

## CSV

CSV files use one row per step. Vectors may be represented as indexed columns, while nested horizons use JSON encoded columns.

Example columns:

```text
t,x0,x1,u0,r0,r1,x_pred,u_pred,constraint_margin,cost,cost_terms,solver_status,solver_iter,solve_time_ms
```

`x_pred`, `u_pred`, `constraint_margin`, and `cost_terms` should be JSON text when present.

## NPZ

NPZ files contain NumPy arrays with consistent leading dimensions.

Required keys:

- `t`
- `x`
- `u`

Optional keys:

- `r`
- `y`
- `x_pred`
- `u_pred`
- `constraint_margin`
- `cost`
- `solver_status`
- `solver_iter`
- `solve_time_ms`
- `objective`

NPZ intentionally does not support `cost_terms` mappings because those commonly
require object/pickle arrays. Use JSONL or CSV JSON fields when structured cost
breakdowns are needed.

## Validation

Importers should reject files that cannot be parsed, warn about missing optional fields, and never execute code embedded in log files.
