"""Generate deterministic example MPCViz logs."""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent


def build_steps(n_steps: int = 60) -> list[dict[str, object]]:
    rng = np.random.default_rng(7)
    steps: list[dict[str, object]] = []
    x = np.array([1.8, -0.8])
    for index in range(n_steps):
        t = index * 0.1
        ref = np.array([0.25 * np.sin(0.22 * index), 0.0])
        u = np.array([-0.42 * (x[0] - ref[0]) - 0.18 * x[1]])
        u += 0.02 * np.sin(index / 4)
        horizon = 12
        x_pred = []
        u_pred = []
        pred_x = x.copy()
        for _horizon_index in range(horizon):
            pred_u = np.array([-0.4 * (pred_x[0] - ref[0]) - 0.16 * pred_x[1]])
            pred_x = np.array(
                [
                    pred_x[0] + 0.1 * pred_x[1],
                    pred_x[1] + 0.1 * pred_u[0],
                ]
            )
            x_pred.append(pred_x.tolist())
            u_pred.append(pred_u.tolist())
        constraint_margin = [
            2.2 - abs(x[0]),
            1.0 - abs(u[0]),
            0.12 if index not in {24, 25, 26} else -0.05 * (index - 23),
        ]
        tracking = float(np.sum((x - ref) ** 2))
        effort = float(0.1 * np.sum(u**2))
        status = "solved" if index not in {36, 37} else "max_iter"
        step = {
            "step": index,
            "t": round(t, 6),
            "x": x.round(6).tolist(),
            "u": u.round(6).tolist(),
            "y": [round(float(x[0] + rng.normal(0, 0.015)), 6)],
            "r": ref.round(6).tolist(),
            "x_pred": [[round(float(value), 6) for value in row] for row in x_pred],
            "u_pred": [[round(float(value), 6) for value in row] for row in u_pred],
            "cost": round(tracking + effort, 6),
            "cost_terms": {
                "tracking": round(tracking, 6),
                "effort": round(effort, 6),
                "terminal": round(0.2 * float(np.sum((np.array(x_pred[-1]) - ref) ** 2)), 6),
            },
            "solver_status": status,
            "solver_iter": int(11 + (index % 6) + (8 if status == "max_iter" else 0)),
            "solve_time_ms": round(float(1.6 + 0.08 * (index % 9) + rng.uniform(0, 0.15)), 6),
            "objective": round(1.1 * (tracking + effort), 6),
            "constraint_margin": [round(float(value), 6) for value in constraint_margin],
            "active_constraints": ["soft_path"] if index in {24, 25, 26} else [],
        }
        steps.append(step)
        x = np.array([x[0] + 0.1 * x[1], x[1] + 0.1 * u[0]])
    return steps


def write_jsonl(steps: list[dict[str, object]]) -> None:
    with (ROOT / "linear_mpc_run.jsonl").open("w", encoding="utf-8") as handle:
        handle.write(json.dumps({"metadata": {"plant": "double-integrator", "sample_time": 0.1}}) + "\n")
        for step in steps:
            handle.write(json.dumps(step, separators=(",", ":")) + "\n")


def write_csv(steps: list[dict[str, object]]) -> None:
    rows = []
    for step in steps:
        rows.append(
            {
                "step": step["step"],
                "t": step["t"],
                "x0": step["x"][0],  # type: ignore[index]
                "x1": step["x"][1],  # type: ignore[index]
                "u0": step["u"][0],  # type: ignore[index]
                "r0": step["r"][0],  # type: ignore[index]
                "r1": step["r"][1],  # type: ignore[index]
                "x_pred": json.dumps(step["x_pred"]),
                "u_pred": json.dumps(step["u_pred"]),
                "constraint_margin": json.dumps(step["constraint_margin"]),
                "cost": step["cost"],
                "cost_terms": json.dumps(step["cost_terms"]),
                "solver_status": step["solver_status"],
                "solver_iter": step["solver_iter"],
                "solve_time_ms": step["solve_time_ms"],
                "objective": step["objective"],
            }
        )
    pd.DataFrame(rows).to_csv(ROOT / "linear_mpc_run.csv", index=False)


def write_npz(steps: list[dict[str, object]]) -> None:
    np.savez(
        ROOT / "nmpc_run.npz",
        t=np.asarray([step["t"] for step in steps], dtype=float),
        x=np.asarray([step["x"] for step in steps], dtype=float),
        u=np.asarray([step["u"] for step in steps], dtype=float),
        r=np.asarray([step["r"] for step in steps], dtype=float),
        x_pred=np.asarray([step["x_pred"] for step in steps], dtype=float),
        u_pred=np.asarray([step["u_pred"] for step in steps], dtype=float),
        constraint_margin=np.asarray([step["constraint_margin"] for step in steps], dtype=float),
        cost=np.asarray([step["cost"] for step in steps], dtype=float),
        solver_status=np.asarray([step["solver_status"] for step in steps]),
        solver_iter=np.asarray([step["solver_iter"] for step in steps], dtype=int),
        solve_time_ms=np.asarray([step["solve_time_ms"] for step in steps], dtype=float),
        objective=np.asarray([step["objective"] for step in steps], dtype=float),
    )


def write_bad_jsonl() -> None:
    bad = [
        {"t": 0.0, "x": [1.0, 0.0], "u": [0.2]},
        {"t": 0.1, "x": [0.9, 0.1]},
    ]
    with (ROOT / "bad_missing_u.jsonl").open("w", encoding="utf-8") as handle:
        for row in bad:
            handle.write(json.dumps(row) + "\n")


def main() -> None:
    steps = build_steps()
    write_jsonl(steps)
    write_csv(steps)
    write_npz(steps)
    write_bad_jsonl()


if __name__ == "__main__":
    main()
