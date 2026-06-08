"""Solver diagnostics."""

from __future__ import annotations

from collections import Counter
from dataclasses import dataclass

import numpy as np

from mpcviz.schema import RunLog


@dataclass(frozen=True)
class SolverSummary:
    status_counts: dict[str, int]
    mean_solve_time_ms: float | None
    max_solve_time_ms: float | None
    mean_iterations: float | None
    failure_steps: list[int]


SUCCESS_STATUSES = {"solved", "optimal", "success", "converged", "feasible"}


def summarize_solver(run: RunLog) -> SolverSummary:
    statuses = [step.solver_status or "unknown" for step in run.steps]
    solve_times = np.asarray(
        [step.solve_time_ms for step in run.steps if step.solve_time_ms is not None], dtype=float
    )
    iterations = np.asarray(
        [step.solver_iter for step in run.steps if step.solver_iter is not None], dtype=float
    )
    failure_steps = []
    for index, step in enumerate(run.steps):
        status = (step.solver_status or "unknown").lower()
        if status not in SUCCESS_STATUSES and status != "unknown":
            failure_steps.append(int(step.step or index))
    return SolverSummary(
        status_counts=dict(Counter(statuses)),
        mean_solve_time_ms=float(np.mean(solve_times)) if solve_times.size else None,
        max_solve_time_ms=float(np.max(solve_times)) if solve_times.size else None,
        mean_iterations=float(np.mean(iterations)) if iterations.size else None,
        failure_steps=failure_steps,
    )
