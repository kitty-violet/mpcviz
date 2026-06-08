"""Plotly figures used by the Dash UI and tests."""

from __future__ import annotations

import numpy as np
import plotly.graph_objects as go
from plotly.subplots import make_subplots

from mpcviz.analysis.constraints import summarize_constraints
from mpcviz.analysis.costs import cost_terms_frame
from mpcviz.schema import RunLog, run_to_frame


def trajectory_figure(run: RunLog, *, variable: str = "x0", step_index: int = 0) -> go.Figure:
    frame = run_to_frame(run)
    fig = go.Figure()
    x_axis = frame["t"]
    if variable in frame:
        fig.add_trace(
            go.Scatter(
                x=x_axis,
                y=frame[variable],
                mode="lines+markers",
                name=f"{variable} actual",
                line={"color": "#136f63", "width": 2},
            )
        )
    ref_name = _reference_for(variable)
    if ref_name in frame:
        fig.add_trace(
            go.Scatter(
                x=x_axis,
                y=frame[ref_name],
                mode="lines",
                name=f"{ref_name} reference",
                line={"color": "#c44536", "width": 2, "dash": "dash"},
            )
        )
    if variable.startswith("x"):
        _add_prediction_trace(fig, run, variable, step_index)
    _add_step_marker(fig, run, step_index)
    fig.update_layout(
        title=f"Trajectory: {variable}",
        xaxis_title="time",
        yaxis_title=variable,
        template="plotly_white",
        margin={"l": 50, "r": 24, "t": 56, "b": 48},
        legend={"orientation": "h", "y": 1.08},
    )
    return fig


def control_figure(run: RunLog, *, variable: str = "u0", step_index: int = 0) -> go.Figure:
    frame = run_to_frame(run)
    fig = go.Figure()
    if variable in frame:
        fig.add_trace(
            go.Scatter(
                x=frame["t"],
                y=frame[variable],
                mode="lines+markers",
                name=f"{variable} actual",
                line={"color": "#2f4858", "width": 2},
            )
        )
    if variable.startswith("u"):
        _add_prediction_trace(fig, run, variable, step_index)
    _add_step_marker(fig, run, step_index)
    fig.update_layout(
        title=f"Control input: {variable}",
        xaxis_title="time",
        yaxis_title=variable,
        template="plotly_white",
        margin={"l": 50, "r": 24, "t": 56, "b": 48},
        legend={"orientation": "h", "y": 1.08},
    )
    return fig


def constraints_figure(run: RunLog) -> go.Figure:
    summary = summarize_constraints(run)
    if summary.margins.shape[1] == 0:
        fig = go.Figure()
        fig.add_annotation(
            text="No constraint_margin data found",
            showarrow=False,
            x=0.5,
            y=0.5,
            xref="paper",
            yref="paper",
        )
        fig.update_layout(template="plotly_white", title="Constraint margins")
        return fig
    fig = go.Figure(
        data=[
            go.Heatmap(
                z=summary.margins.T,
                x=[step.t for step in run.steps],
                y=summary.labels,
                colorscale=[
                    [0.0, "#c44536"],
                    [0.5, "#f4d35e"],
                    [1.0, "#136f63"],
                ],
                colorbar={"title": "margin"},
            )
        ]
    )
    for index, step in enumerate(run.steps):
        row = summary.margins[index]
        if np.any(row[np.isfinite(row)] < 0):
            fig.add_vline(x=step.t, line={"color": "#c44536", "dash": "dot", "width": 1})
    fig.update_layout(
        title="Constraint margin heatmap",
        xaxis_title="time",
        yaxis_title="constraint",
        template="plotly_white",
        margin={"l": 90, "r": 24, "t": 56, "b": 48},
    )
    return fig


def solver_figure(run: RunLog) -> go.Figure:
    frame = run_to_frame(run)
    fig = make_subplots(
        rows=3,
        cols=1,
        shared_xaxes=True,
        subplot_titles=("Solve time", "Iterations", "Objective / cost"),
        vertical_spacing=0.08,
    )
    if "solve_time_ms" in frame:
        fig.add_trace(
            go.Scatter(
                x=frame["t"],
                y=frame["solve_time_ms"],
                mode="lines+markers",
                name="solve_time_ms",
                line={"color": "#136f63"},
            ),
            row=1,
            col=1,
        )
    if "solver_iter" in frame:
        fig.add_trace(
            go.Bar(x=frame["t"], y=frame["solver_iter"], name="solver_iter", marker_color="#2f4858"),
            row=2,
            col=1,
        )
    if "objective" in frame:
        fig.add_trace(
            go.Scatter(x=frame["t"], y=frame["objective"], mode="lines", name="objective"),
            row=3,
            col=1,
        )
    if "cost" in frame:
        fig.add_trace(
            go.Scatter(x=frame["t"], y=frame["cost"], mode="lines", name="cost"),
            row=3,
            col=1,
        )
    fig.update_layout(template="plotly_white", height=650, margin={"l": 55, "r": 24, "t": 56, "b": 48})
    fig.update_xaxes(title_text="time", row=3, col=1)
    return fig


def cost_breakdown_figure(run: RunLog) -> go.Figure:
    frame = cost_terms_frame(run)
    fig = go.Figure()
    ignored = {"step", "t", "cost"}
    for column in frame.columns:
        if column in ignored:
            continue
        fig.add_trace(go.Scatter(x=frame["t"], y=frame[column], mode="lines", stackgroup="cost", name=column))
    if len(fig.data) == 0 and "cost" in frame:
        fig.add_trace(go.Scatter(x=frame["t"], y=frame["cost"], mode="lines", name="cost"))
    fig.update_layout(
        title="Cost breakdown",
        xaxis_title="time",
        yaxis_title="cost",
        template="plotly_white",
        margin={"l": 55, "r": 24, "t": 56, "b": 48},
        legend={"orientation": "h", "y": 1.08},
    )
    return fig


def compare_figure(primary: RunLog, secondary: RunLog | None = None) -> go.Figure:
    fig = go.Figure()
    for run, color in ((primary, "#136f63"), (secondary, "#c44536")):
        if run is None:
            continue
        frame = run_to_frame(run)
        if "x0" in frame:
            fig.add_trace(
                go.Scatter(
                    x=frame["t"],
                    y=frame["x0"],
                    mode="lines",
                    name=f"{run.name} x0",
                    line={"color": color, "width": 2},
                )
            )
    fig.update_layout(
        title="Run comparison",
        xaxis_title="time",
        yaxis_title="x0",
        template="plotly_white",
        margin={"l": 55, "r": 24, "t": 56, "b": 48},
        legend={"orientation": "h", "y": 1.08},
    )
    return fig


def _add_prediction_trace(fig: go.Figure, run: RunLog, variable: str, step_index: int) -> None:
    step_index = min(max(step_index, 0), run.n_steps - 1)
    step = run.steps[step_index]
    pred = step.x_pred if variable.startswith("x") else step.u_pred
    if pred is None:
        return
    dim_index = int(variable[1:])
    pred_array = np.asarray(pred, dtype=float)
    if dim_index >= pred_array.shape[1]:
        return
    dt = _median_dt(run)
    horizon_t = [step.t + dt * offset for offset in range(pred_array.shape[0])]
    fig.add_trace(
        go.Scatter(
            x=horizon_t,
            y=pred_array[:, dim_index],
            mode="lines+markers",
            name=f"{variable} predicted horizon",
            line={"color": "#f4a261", "width": 3},
        )
    )


def _add_step_marker(fig: go.Figure, run: RunLog, step_index: int) -> None:
    step_index = min(max(step_index, 0), run.n_steps - 1)
    fig.add_vline(x=run.steps[step_index].t, line={"color": "#2f4858", "dash": "dot", "width": 1})


def _reference_for(variable: str) -> str:
    if variable.startswith("x"):
        return f"r{variable[1:]}"
    return "r0"


def _median_dt(run: RunLog) -> float:
    if run.n_steps < 2:
        return 1.0
    values = np.diff([step.t for step in run.steps])
    values = values[np.isfinite(values)]
    return float(np.median(values)) if values.size else 1.0
