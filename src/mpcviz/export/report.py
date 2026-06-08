"""Markdown and HTML report export."""

from __future__ import annotations

from datetime import UTC, datetime
from pathlib import Path
from typing import Literal

from jinja2 import Environment, Template, select_autoescape

from mpcviz.analysis.compare import compare_runs
from mpcviz.analysis.constraints import summarize_constraints
from mpcviz.analysis.costs import summarize_costs
from mpcviz.analysis.solver import summarize_solver
from mpcviz.app.figures import compare_figure, constraints_figure, solver_figure, trajectory_figure
from mpcviz.schema import RunLog

REPORT_TEMPLATE = Template(
    """# MPCViz Report: {{ run.name }}

Generated: {{ generated_at }}

Source: {{ run.source_path or "memory" }}

## Summary

| Metric | Value |
| --- | ---: |
| Steps | {{ run.n_steps }} |
| State dimension | {{ run.x_dim }} |
| Control dimension | {{ run.u_dim }} |
| Time range | {{ "%.4g"|format(run.time_range[0]) }} to {{ "%.4g"|format(run.time_range[1]) }} |
| Constraint violations | {{ constraint.violation_steps|length }} |
| Minimum constraint margin | {{ constraint.min_margin if constraint.min_margin is not none else "n/a" }} |
| Mean solve time (ms) | {{ solver.mean_solve_time_ms if solver.mean_solve_time_ms is not none else "n/a" }} |
| Max solve time (ms) | {{ solver.max_solve_time_ms if solver.max_solve_time_ms is not none else "n/a" }} |
| Mean solver iterations | {{ solver.mean_iterations if solver.mean_iterations is not none else "n/a" }} |
| Total cost | {{ costs.total_cost if costs.total_cost is not none else "n/a" }} |

## Solver Status

{% for status, count in solver.status_counts.items() -%}
- {{ status }}: {{ count }}
{% else -%}
- No solver status values were provided.
{% endfor %}

## Constraint Violations

{% if constraint.violation_steps -%}
Violation steps: {{ constraint.violation_steps[:100] }}
{% else -%}
No negative constraint margins were found.
{% endif %}

## Cost Terms

{% for name, value in costs.terms.items() -%}
- {{ name }}: {{ "%.6g"|format(value) }}
{% else -%}
- No cost_terms were provided.
{% endfor %}

## Run Metrics

| Run | Steps | Duration | Violations | Mean solve ms | Mean tracking error |
| --- | ---: | ---: | ---: | ---: | ---: |
{% for row in metrics -%}
| {{ row.name }} | {{ row.n_steps }} | {{ "%.4g"|format(row.duration) }} | {{ row.violation_count }} | {{ row.mean_solve_time_ms if row.mean_solve_time_ms is not none else "n/a" }} | {{ row.mean_tracking_error if row.mean_tracking_error is not none else "n/a" }} |
{% endfor %}

## Safety Boundary

MPCViz is an offline analysis and visualization tool. It does not connect to hardware,
solve control actions for live equipment, or provide safety certification. All reports
must be reviewed by a qualified human before engineering decisions are made.
"""
)


HTML_ENV = Environment(autoescape=select_autoescape(default_for_string=True, default=True))
HTML_TEMPLATE = HTML_ENV.from_string(
    """<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>MPCViz Report - {{ run.name }}</title>
  <style>
    body { font-family: Segoe UI, Arial, sans-serif; margin: 0; background: #f6f7f4; color: #1e2528; }
    header { background: #1e2528; color: #f7f3e8; padding: 22px 28px; border-bottom: 4px solid #d8a03d; }
    main { max-width: 1180px; margin: 0 auto; padding: 22px; }
    section { margin: 18px 0; background: white; border: 1px solid #dce2df; border-radius: 8px; padding: 16px; }
    table { border-collapse: collapse; width: 100%; }
    th, td { border-bottom: 1px solid #e5ebe8; padding: 8px; text-align: left; }
    th { color: #536469; }
    .grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(160px, 1fr)); gap: 10px; }
    .metric { border: 1px solid #e0e6e3; border-radius: 6px; padding: 10px; }
    .metric span { display: block; color: #66777b; font-size: 12px; }
    .metric strong { display: block; margin-top: 4px; font-size: 18px; }
  </style>
</head>
<body>
  <header>
    <h1>MPCViz Report: {{ run.name }}</h1>
    <p>Generated {{ generated_at }} from {{ run.source_path or "memory" }}</p>
  </header>
  <main>
    <section>
      <h2>Summary</h2>
      <div class="grid">
        <div class="metric"><span>Steps</span><strong>{{ run.n_steps }}</strong></div>
        <div class="metric"><span>x/u dim</span><strong>{{ run.x_dim }}/{{ run.u_dim }}</strong></div>
        <div class="metric"><span>Violations</span><strong>{{ constraint.violation_steps|length }}</strong></div>
        <div class="metric"><span>Mean solve ms</span><strong>{{ solver.mean_solve_time_ms if solver.mean_solve_time_ms is not none else "n/a" }}</strong></div>
      </div>
    </section>
    <section>
      <h2>Trajectory</h2>
      {{ trajectory_html|safe }}
    </section>
    <section>
      <h2>Constraints</h2>
      {{ constraints_html|safe }}
    </section>
    <section>
      <h2>Solver</h2>
      {{ solver_html|safe }}
    </section>
    <section>
      <h2>Compare</h2>
      {{ compare_html|safe }}
      <table>
        <thead><tr><th>Run</th><th>Steps</th><th>Duration</th><th>Violations</th><th>Mean solve ms</th><th>Mean tracking error</th></tr></thead>
        <tbody>
          {% for row in metrics %}
          <tr><td>{{ row.name }}</td><td>{{ row.n_steps }}</td><td>{{ "%.4g"|format(row.duration) }}</td><td>{{ row.violation_count }}</td><td>{{ row.mean_solve_time_ms if row.mean_solve_time_ms is not none else "n/a" }}</td><td>{{ row.mean_tracking_error if row.mean_tracking_error is not none else "n/a" }}</td></tr>
          {% endfor %}
        </tbody>
      </table>
    </section>
    <section>
      <h2>Safety Boundary</h2>
      <p>MPCViz is an offline analysis and visualization tool. It does not connect to hardware, solve control actions for live equipment, or provide safety certification.</p>
    </section>
  </main>
</body>
</html>
"""
)


def export_report(
    run: RunLog,
    out: str | Path,
    *,
    secondary: RunLog | None = None,
    fmt: Literal["auto", "markdown", "html"] = "auto",
) -> Path:
    output = Path(out)
    output.parent.mkdir(parents=True, exist_ok=True)
    report_format = _resolve_format(output, fmt)
    context = _context(run, secondary)
    if report_format == "markdown":
        output.write_text(REPORT_TEMPLATE.render(**context), encoding="utf-8")
    else:
        html_context = {
            **context,
            "trajectory_html": trajectory_figure(run).to_html(full_html=False, include_plotlyjs="cdn"),
            "constraints_html": constraints_figure(run).to_html(full_html=False, include_plotlyjs=False),
            "solver_html": solver_figure(run).to_html(full_html=False, include_plotlyjs=False),
            "compare_html": compare_figure(run, secondary).to_html(full_html=False, include_plotlyjs=False),
        }
        output.write_text(HTML_TEMPLATE.render(**html_context), encoding="utf-8")
    return output


def _context(run: RunLog, secondary: RunLog | None) -> dict[str, object]:
    return {
        "run": run,
        "secondary": secondary,
        "generated_at": datetime.now(UTC).isoformat(timespec="seconds"),
        "constraint": summarize_constraints(run),
        "solver": summarize_solver(run),
        "costs": summarize_costs(run),
        "metrics": compare_runs(run, secondary),
    }


def _resolve_format(output: Path, fmt: str) -> Literal["markdown", "html"]:
    if fmt != "auto":
        return "markdown" if fmt == "markdown" else "html"
    if output.suffix.lower() in {".md", ".markdown"}:
        return "markdown"
    return "html"
