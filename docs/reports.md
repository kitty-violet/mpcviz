# Report Export

MPCViz reports are intended for offline review and collaboration.

## Expected Contents

Reports include:

- Input file names or user-provided run labels.
- Summary statistics for solver status, solve time, and constraint activity when available.
- Constraint violation steps.
- Cost-term totals.
- Run comparison metrics when a second run is provided.
- Export timestamp.
- A safety-boundary reminder.

## Commands

```bash
mpcviz export-report examples/linear_mpc_run.jsonl --out report.html
mpcviz export-report examples/linear_mpc_run.jsonl --out report.md
mpcviz export-report examples/linear_mpc_run.jsonl --compare examples/nmpc_run.npz --out comparison.html
```

## Privacy

Reports include the source path recorded by the loader. For public sharing, review generated reports and remove local paths, operator names, plant identifiers, or proprietary process values as needed.

## Reproducibility

When possible, reports should capture the view configuration used to generate charts so a reviewer can recreate the same analysis from the original logs.
