"""Dash callback registration."""

from __future__ import annotations

from dash import Input, Output, State, callback_context, dcc, html

from mpcviz.analysis.compare import compare_runs
from mpcviz.analysis.constraints import summarize_constraints
from mpcviz.analysis.solver import summarize_solver
from mpcviz.app.figures import (
    compare_figure,
    constraints_figure,
    control_figure,
    cost_breakdown_figure,
    solver_figure,
    trajectory_figure,
)
from mpcviz.schema import RunLog


def register_callbacks(app, run: RunLog, secondary: RunLog | None = None) -> None:
    @app.callback(
        Output("tab-content", "children"),
        Input("tabs", "value"),
        Input("state-select", "value"),
        Input("control-select", "value"),
        Input("step-slider", "value"),
    )
    def render_tab(tab: str, state_name: str, control_name: str, step_index: int):
        step_index = int(step_index or 0)
        if tab == "constraints":
            summary = summarize_constraints(run)
            violation_nodes = [
                html.Li(f"step {step}") for step in summary.violation_steps[:80]
            ] or [html.Li("none")]
            return html.Div(
                className="plot-grid",
                children=[
                    html.Div(
                        className="notice",
                        children=(
                            f"Minimum margin: {_fmt(summary.min_margin)}; "
                            f"violating steps: {len(summary.violation_steps)}"
                        ),
                    ),
                    dcc.Graph(figure=constraints_figure(run), config={"responsive": True}),
                    html.Ul(className="violations", children=violation_nodes),
                ],
            )
        if tab == "solver":
            solver = summarize_solver(run)
            status_text = ", ".join(f"{key}: {value}" for key, value in solver.status_counts.items())
            return html.Div(
                className="plot-grid",
                children=[
                    html.Div(
                        className="notice",
                        children=(
                            f"Status counts: {status_text or 'none'}; "
                            f"failure steps: {solver.failure_steps[:20] or 'none'}"
                        ),
                    ),
                    dcc.Graph(figure=solver_figure(run), config={"responsive": True}),
                    dcc.Graph(figure=cost_breakdown_figure(run), config={"responsive": True}),
                ],
            )
        if tab == "compare":
            rows = compare_runs(run, secondary)
            table = html.Table(
                children=[
                    html.Thead(
                        html.Tr(
                            [
                                html.Th("run"),
                                html.Th("steps"),
                                html.Th("duration"),
                                html.Th("violations"),
                                html.Th("mean solve ms"),
                                html.Th("tracking error"),
                            ]
                        )
                    ),
                    html.Tbody(
                        [
                            html.Tr(
                                [
                                    html.Td(row.name),
                                    html.Td(row.n_steps),
                                    html.Td(f"{row.duration:.4g}"),
                                    html.Td(row.violation_count),
                                    html.Td(_fmt(row.mean_solve_time_ms)),
                                    html.Td(_fmt(row.mean_tracking_error)),
                                ]
                            )
                            for row in rows
                        ]
                    ),
                ]
            )
            return html.Div(
                className="plot-grid",
                children=[
                    html.Div(
                        className="notice",
                        children="Add --compare path/to/second_run to overlay another run.",
                    ),
                    dcc.Graph(figure=compare_figure(run, secondary), config={"responsive": True}),
                    table,
                ],
            )
        return html.Div(
            className="plot-grid",
            children=[
                dcc.Graph(
                    figure=trajectory_figure(run, variable=state_name, step_index=step_index),
                    config={"responsive": True},
                ),
                dcc.Graph(
                    figure=control_figure(run, variable=control_name, step_index=step_index),
                    config={"responsive": True},
                ),
            ],
        )

    @app.callback(
        Output("step-slider", "value"),
        Input("prev-step", "n_clicks"),
        Input("next-step", "n_clicks"),
        Input("play-interval", "n_intervals"),
        State("step-slider", "value"),
        prevent_initial_call=True,
    )
    def step_buttons(prev_clicks: int, next_clicks: int, ticks: int, current: int):
        del prev_clicks, next_clicks, ticks
        source = callback_context.triggered[0]["prop_id"].split(".")[0]
        current = int(current or 0)
        if source == "prev-step":
            return max(0, current - 1)
        return min(run.n_steps - 1, current + 1)

    @app.callback(
        Output("play-interval", "disabled"),
        Output("play-toggle", "children"),
        Input("play-toggle", "n_clicks"),
        State("play-interval", "disabled"),
        prevent_initial_call=True,
    )
    def toggle_play(_clicks: int, disabled: bool):
        next_disabled = not disabled
        return next_disabled, "Play" if next_disabled else "Pause"


def _fmt(value: float | None) -> str:
    return "n/a" if value is None else f"{value:.4g}"
