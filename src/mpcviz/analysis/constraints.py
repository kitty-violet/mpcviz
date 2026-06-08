"""Constraint-margin diagnostics."""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from mpcviz.schema import RunLog


@dataclass(frozen=True)
class ConstraintSummary:
    margins: np.ndarray
    labels: list[str]
    violation_steps: list[int]
    min_margin: float | None
    active_steps: list[int]


def summarize_constraints(run: RunLog, *, active_tolerance: float = 1e-6) -> ConstraintSummary:
    rows: list[np.ndarray] = []
    max_width = 0
    for step in run.steps:
        if step.constraint_margin is None:
            row = np.asarray([], dtype=float)
        else:
            row = np.asarray(step.constraint_margin, dtype=float).reshape(-1)
        rows.append(row)
        max_width = max(max_width, row.size)

    if max_width == 0:
        return ConstraintSummary(
            margins=np.empty((run.n_steps, 0)),
            labels=[],
            violation_steps=[],
            min_margin=None,
            active_steps=[],
        )

    margins = np.full((run.n_steps, max_width), np.nan, dtype=float)
    for index, row in enumerate(rows):
        margins[index, : row.size] = row
    violation_mask = np.any(margins < 0, axis=1)
    active_mask = np.any(np.abs(margins) <= active_tolerance, axis=1)
    finite = margins[np.isfinite(margins)]
    min_margin = float(np.min(finite)) if finite.size else None
    labels = [f"constraint_{index}" for index in range(max_width)]
    return ConstraintSummary(
        margins=margins,
        labels=labels,
        violation_steps=[int(run.steps[index].step or index) for index in np.where(violation_mask)[0]],
        min_margin=min_margin,
        active_steps=[int(run.steps[index].step or index) for index in np.where(active_mask)[0]],
    )
