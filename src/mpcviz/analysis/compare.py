"""Run comparison metrics."""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from mpcviz.analysis.constraints import summarize_constraints
from mpcviz.analysis.solver import summarize_solver
from mpcviz.schema import RunLog


@dataclass(frozen=True)
class RunMetrics:
    name: str
    n_steps: int
    x_dim: int
    u_dim: int
    duration: float
    mean_solve_time_ms: float | None
    max_solve_time_ms: float | None
    violation_count: int
    mean_tracking_error: float | None


def run_metrics(run: RunLog) -> RunMetrics:
    solver = summarize_solver(run)
    constraints = summarize_constraints(run)
    errors = []
    for step in run.steps:
        if step.r is None:
            continue
        ref = np.asarray(step.r, dtype=float)
        x = np.asarray(step.x, dtype=float)
        if ref.size == 1:
            ref = np.full_like(x, ref.item())
        if ref.size == x.size:
            errors.append(float(np.linalg.norm(x - ref)))
    t0, t1 = run.time_range
    return RunMetrics(
        name=run.name,
        n_steps=run.n_steps,
        x_dim=run.x_dim,
        u_dim=run.u_dim,
        duration=float(t1 - t0),
        mean_solve_time_ms=solver.mean_solve_time_ms,
        max_solve_time_ms=solver.max_solve_time_ms,
        violation_count=len(constraints.violation_steps),
        mean_tracking_error=float(np.mean(errors)) if errors else None,
    )


def compare_runs(primary: RunLog, secondary: RunLog | None = None) -> list[RunMetrics]:
    metrics = [run_metrics(primary)]
    if secondary is not None:
        metrics.append(run_metrics(secondary))
    return metrics
