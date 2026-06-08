from __future__ import annotations

from pathlib import Path

from mpcviz.analysis.compare import compare_runs, run_metrics
from mpcviz.analysis.constraints import summarize_constraints
from mpcviz.analysis.solver import summarize_solver
from mpcviz.app.figures import constraints_figure, solver_figure, trajectory_figure
from mpcviz.export.report import export_report
from mpcviz.schema import make_run


def _run():
    return make_run(
        [
            {
                "t": 0.0,
                "x": [1.0, 0.0],
                "u": [0.1],
                "r": [0.0, 0.0],
                "x_pred": [[1.0, 0.0], [0.9, -0.1]],
                "constraint_margin": [0.2, 0.1],
                "cost": 1.0,
                "cost_terms": {"tracking": 0.9, "effort": 0.1},
                "solver_status": "solved",
                "solver_iter": 8,
                "solve_time_ms": 1.4,
                "objective": 1.1,
            },
            {
                "t": 0.1,
                "x": [0.9, -0.1],
                "u": [0.08],
                "r": [0.0, 0.0],
                "constraint_margin": [-0.03, 0.2],
                "cost": 0.8,
                "cost_terms": {"tracking": 0.72, "effort": 0.08},
                "solver_status": "max_iter",
                "solver_iter": 30,
                "solve_time_ms": 2.3,
                "objective": 0.9,
            },
        ],
        name="unit-run",
    )


def test_constraint_summary_flags_violations():
    summary = summarize_constraints(_run())

    assert summary.min_margin == -0.03
    assert summary.violation_steps == [1]
    assert summary.margins.shape == (2, 2)


def test_solver_summary_counts_failures():
    summary = summarize_solver(_run())

    assert summary.status_counts == {"solved": 1, "max_iter": 1}
    assert summary.failure_steps == [1]
    assert summary.max_solve_time_ms == 2.3


def test_run_metrics_and_compare():
    run = _run()

    metrics = run_metrics(run)
    compared = compare_runs(run, run)

    assert metrics.violation_count == 1
    assert len(compared) == 2


def test_figures_have_expected_traces():
    run = _run()

    trajectory = trajectory_figure(run, variable="x0", step_index=0)
    constraints = constraints_figure(run)
    solver = solver_figure(run)

    assert len(trajectory.data) >= 2
    assert constraints.data[0].type == "heatmap"
    assert len(solver.data) >= 3


def test_export_markdown_and_html(tmp_path: Path):
    run = _run()
    md_path = tmp_path / "report.md"
    html_path = tmp_path / "report.html"

    export_report(run, md_path)
    export_report(run, html_path)

    assert "MPCViz Report" in md_path.read_text(encoding="utf-8")
    assert "<html" in html_path.read_text(encoding="utf-8")


def test_export_report_creates_parent_directory(tmp_path: Path):
    run = _run()
    html_path = tmp_path / "missing" / "nested" / "report.html"

    export_report(run, html_path)

    assert html_path.exists()


def test_export_html_escapes_run_name(tmp_path: Path):
    run = _run()
    run.name = "unit <run>"
    html_path = tmp_path / "report.html"

    export_report(run, html_path)

    html = html_path.read_text(encoding="utf-8")
    assert "MPCViz Report - unit &lt;run&gt;" in html
    assert "<h1>MPCViz Report: unit <run></h1>" not in html
