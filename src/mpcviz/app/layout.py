"""Dash layout for the MPCViz web app."""

from __future__ import annotations

import numpy as np
from dash import dcc, html

from mpcviz.analysis.compare import run_metrics
from mpcviz.analysis.constraints import summarize_constraints
from mpcviz.analysis.solver import summarize_solver
from mpcviz.schema import RunLog, vector_names


def build_layout(run: RunLog, secondary: RunLog | None = None) -> html.Div:
    x_options = [{"label": name, "value": name} for name in vector_names("x", run.x_dim)]
    u_options = [{"label": name, "value": name} for name in vector_names("u", run.u_dim)]
    return html.Div(
        className="page",
        children=[
            html.Header(
                className="topbar",
                children=[
                    html.Div(
                        children=[
                            html.H1("MPCViz"),
                            html.P("Offline MPC/NMPC run-log debugger"),
                        ]
                    ),
                    html.Div(className="source-pill", children=run.source_path or run.name),
                ],
            ),
            html.Main(
                className="shell",
                children=[
                    html.Aside(
                        className="sidebar",
                        children=[
                            html.H2("Run"),
                            _run_info(run, secondary),
                            html.H2("Signals"),
                            html.Label("State variable", htmlFor="state-select"),
                            dcc.Dropdown(
                                id="state-select",
                                options=x_options,
                                value=x_options[0]["value"],
                                clearable=False,
                            ),
                            html.Label("Control variable", htmlFor="control-select"),
                            dcc.Dropdown(
                                id="control-select",
                                options=u_options,
                                value=u_options[0]["value"],
                                clearable=False,
                            ),
                            html.Label("Step", htmlFor="step-slider"),
                            dcc.Slider(
                                id="step-slider",
                                min=0,
                                max=run.n_steps - 1,
                                value=0,
                                step=1,
                                marks=_slider_marks(run.n_steps),
                                tooltip={"placement": "bottom", "always_visible": False},
                            ),
                            html.Div(
                                className="button-row",
                                children=[
                                    html.Button("Prev", id="prev-step", n_clicks=0),
                                    html.Button("Next", id="next-step", n_clicks=0),
                                    html.Button("Play", id="play-toggle", n_clicks=0),
                                ],
                            ),
                            dcc.Interval(id="play-interval", interval=650, disabled=True),
                        ],
                    ),
                    html.Section(
                        className="workspace",
                        children=[
                            dcc.Tabs(
                                id="tabs",
                                value="trajectory",
                                children=[
                                    dcc.Tab(label="Trajectory", value="trajectory"),
                                    dcc.Tab(label="Constraints", value="constraints"),
                                    dcc.Tab(label="Solver", value="solver"),
                                    dcc.Tab(label="Compare", value="compare"),
                                ],
                            ),
                            html.Div(id="tab-content", className="tab-content"),
                        ],
                    ),
                ],
            ),
        ],
    )


def app_styles() -> str:
    return """
    :root {
      color-scheme: light;
      font-family: Inter, Segoe UI, Roboto, Arial, sans-serif;
      background: #f6f7f4;
      color: #1e2528;
    }
    body { margin: 0; background: #f6f7f4; }
    .topbar {
      min-height: 76px;
      display: flex;
      align-items: center;
      justify-content: space-between;
      padding: 12px 24px;
      background: #1e2528;
      color: #f7f3e8;
      border-bottom: 4px solid #d8a03d;
      box-sizing: border-box;
    }
    .topbar h1 { margin: 0; font-size: 28px; line-height: 1.1; letter-spacing: 0; }
    .topbar p { margin: 4px 0 0; color: #cbd6d2; font-size: 14px; }
    .source-pill {
      max-width: 50vw;
      overflow: hidden;
      text-overflow: ellipsis;
      white-space: nowrap;
      border: 1px solid #516066;
      color: #f7f3e8;
      padding: 8px 10px;
      border-radius: 6px;
      font-size: 13px;
    }
    .shell {
      display: grid;
      grid-template-columns: minmax(250px, 300px) 1fr;
      min-height: calc(100vh - 76px);
    }
    .sidebar {
      background: #ffffff;
      border-right: 1px solid #dce2df;
      padding: 18px;
      box-sizing: border-box;
    }
    .sidebar h2 {
      margin: 16px 0 10px;
      font-size: 14px;
      text-transform: uppercase;
      color: #536469;
      letter-spacing: 0;
    }
    .sidebar label {
      display: block;
      margin: 14px 0 6px;
      font-size: 13px;
      font-weight: 650;
      color: #2f3a3d;
    }
    .run-grid {
      display: grid;
      grid-template-columns: 1fr 1fr;
      gap: 8px;
    }
    .metric {
      border: 1px solid #e0e6e3;
      border-radius: 6px;
      padding: 8px;
      background: #fbfcfb;
    }
    .metric span { display: block; color: #66777b; font-size: 12px; }
    .metric strong { display: block; margin-top: 3px; font-size: 16px; color: #1e2528; }
    .button-row { display: grid; grid-template-columns: 1fr 1fr 1fr; gap: 8px; margin-top: 18px; }
    button {
      border: 1px solid #bfccca;
      background: #f7f9f8;
      color: #1e2528;
      border-radius: 6px;
      padding: 8px;
      cursor: pointer;
    }
    button:hover { border-color: #136f63; }
    .workspace { padding: 18px 22px 28px; min-width: 0; }
    .tab-content {
      margin-top: 14px;
      background: #ffffff;
      border: 1px solid #dce2df;
      border-radius: 8px;
      padding: 14px;
    }
    .plot-grid {
      display: grid;
      grid-template-columns: 1fr;
      gap: 14px;
    }
    .notice {
      padding: 12px;
      border-left: 4px solid #d8a03d;
      background: #fff8e8;
      color: #493b18;
      border-radius: 4px;
      margin-bottom: 12px;
    }
    .violations {
      margin: 10px 0 0;
      padding: 0;
      list-style: none;
      display: flex;
      flex-wrap: wrap;
      gap: 6px;
    }
    .violations li {
      border: 1px solid #f1b4ab;
      color: #862f24;
      background: #fff1ef;
      border-radius: 6px;
      padding: 4px 7px;
      font-size: 12px;
    }
    @media (max-width: 850px) {
      .topbar { align-items: flex-start; flex-direction: column; gap: 10px; }
      .source-pill { max-width: 100%; }
      .shell { grid-template-columns: 1fr; }
      .sidebar { border-right: 0; border-bottom: 1px solid #dce2df; }
    }
    """


def _run_info(run: RunLog, secondary: RunLog | None) -> html.Div:
    metrics = run_metrics(run)
    solver = summarize_solver(run)
    constraints = summarize_constraints(run)
    items = [
        ("steps", str(run.n_steps)),
        ("x/u dim", f"{run.x_dim}/{run.u_dim}"),
        ("duration", f"{metrics.duration:.3g}"),
        ("violations", str(len(constraints.violation_steps))),
        ("mean solve", _fmt(solver.mean_solve_time_ms, "ms")),
        ("compare", secondary.name if secondary else "none"),
    ]
    return html.Div(
        className="run-grid",
        children=[
            html.Div(className="metric", children=[html.Span(label), html.Strong(value)])
            for label, value in items
        ],
    )


def _slider_marks(n_steps: int) -> dict[int, str]:
    if n_steps <= 8:
        return {index: str(index) for index in range(n_steps)}
    marks = {0: "0", n_steps - 1: str(n_steps - 1)}
    for index in np.linspace(0, n_steps - 1, 5, dtype=int):
        marks[int(index)] = str(int(index))
    return marks


def _fmt(value: float | None, unit: str) -> str:
    return "n/a" if value is None else f"{value:.3g} {unit}"
