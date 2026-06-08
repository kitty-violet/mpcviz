"""Cost breakdown helpers."""

from __future__ import annotations

from dataclasses import dataclass

import pandas as pd

from mpcviz.schema import RunLog


@dataclass(frozen=True)
class CostSummary:
    total_cost: float | None
    mean_cost: float | None
    terms: dict[str, float]


def summarize_costs(run: RunLog) -> CostSummary:
    costs = [step.cost for step in run.steps if step.cost is not None]
    term_totals: dict[str, float] = {}
    for step in run.steps:
        for name, value in step.cost_terms.items():
            term_totals[name] = term_totals.get(name, 0.0) + float(value)
    total = float(sum(costs)) if costs else None
    mean = float(sum(costs) / len(costs)) if costs else None
    return CostSummary(total_cost=total, mean_cost=mean, terms=term_totals)


def cost_terms_frame(run: RunLog) -> pd.DataFrame:
    rows = []
    for step in run.steps:
        row = {"step": step.step, "t": step.t, "cost": step.cost}
        row.update(step.cost_terms)
        rows.append(row)
    return pd.DataFrame(rows)
