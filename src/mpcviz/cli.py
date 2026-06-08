"""Command-line interface for MPCViz."""

from __future__ import annotations

import sys
from pathlib import Path
from typing import Annotated

import typer
from rich.console import Console
from rich.table import Table
from typer.main import get_command

from mpcviz.analysis.compare import run_metrics
from mpcviz.app.main import create_app
from mpcviz.export.report import export_report
from mpcviz.loaders import load_run
from mpcviz.schema import LogValidationError

app = typer.Typer(
    help="Offline Dash + Plotly debugger for MPC/NMPC run logs.",
    no_args_is_help=True,
)
console = Console()


@app.command("view")
def view_command(
    log_path: Annotated[
        Path,
        typer.Argument(help="JSONL, CSV, or NPZ MPC/NMPC run log."),
    ],
    compare: Annotated[
        Path | None,
        typer.Option("--compare", "-c", help="Optional second run to compare."),
    ] = None,
    host: Annotated[str, typer.Option(help="Dash bind host.")] = "127.0.0.1",
    port: Annotated[int, typer.Option(help="Dash port.")] = 8050,
    no_browser: Annotated[
        bool,
        typer.Option("--no-browser", help="Do not print browser-opening guidance."),
    ] = False,
) -> None:
    """Start the local web app with a run log."""

    try:
        run = load_run(log_path)
        secondary = load_run(compare) if compare else None
    except LogValidationError as exc:
        console.print(f"[bold red]Log error:[/bold red] {exc}")
        raise typer.Exit(2) from exc
    _print_summary(run)
    local_url = f"http://{host}:{port}"
    console.print(f"[bold green]Starting MPCViz[/bold green] at {local_url}")
    if not no_browser:
        console.print("Open the URL above in your browser. Press Ctrl+C to stop the server.")
    dash_app = create_app(run, secondary)
    dash_app.run(host=host, port=port, debug=False)


@app.command("inspect")
def inspect_command(
    log_path: Annotated[Path, typer.Argument(help="JSONL, CSV, or NPZ MPC/NMPC run log.")],
) -> None:
    """Validate a log and print a console summary."""

    try:
        run = load_run(log_path)
    except LogValidationError as exc:
        console.print(f"[bold red]Log error:[/bold red] {exc}")
        raise typer.Exit(2) from exc
    _print_summary(run)


@app.command("export-report")
def export_report_command(
    log_path: Annotated[Path, typer.Argument(help="JSONL, CSV, or NPZ MPC/NMPC run log.")],
    out: Annotated[Path, typer.Option("--out", "-o", help="Output .html or .md report path.")],
    compare: Annotated[
        Path | None,
        typer.Option("--compare", "-c", help="Optional second run to compare in the report."),
    ] = None,
    fmt: Annotated[
        str,
        typer.Option("--format", help="auto, markdown, or html."),
    ] = "auto",
) -> None:
    """Export a Markdown or HTML diagnostics report."""

    if fmt not in {"auto", "markdown", "html"}:
        console.print("[bold red]--format must be auto, markdown, or html[/bold red]")
        raise typer.Exit(2)
    try:
        run = load_run(log_path)
        secondary = load_run(compare) if compare else None
        output = export_report(run, out, secondary=secondary, fmt=fmt)  # type: ignore[arg-type]
    except LogValidationError as exc:
        console.print(f"[bold red]Log error:[/bold red] {exc}")
        raise typer.Exit(2) from exc
    console.print(f"[bold green]Report written:[/bold green] {output}")


def _print_summary(run) -> None:
    metrics = run_metrics(run)
    table = Table(title=f"MPCViz run: {run.name}")
    table.add_column("Metric")
    table.add_column("Value", justify="right")
    table.add_row("source", run.source_path or "memory")
    table.add_row("format", run.format)
    table.add_row("steps", str(metrics.n_steps))
    table.add_row("x_dim", str(metrics.x_dim))
    table.add_row("u_dim", str(metrics.u_dim))
    table.add_row("duration", f"{metrics.duration:.4g}")
    table.add_row("constraint violations", str(metrics.violation_count))
    table.add_row(
        "mean solve ms",
        "n/a" if metrics.mean_solve_time_ms is None else f"{metrics.mean_solve_time_ms:.4g}",
    )
    console.print(table)


def main(argv: list[str] | None = None) -> None:
    """Console entry point.

    Typer keeps subcommands clean, while this tiny dispatcher preserves the
    convenient `mpcviz path/to/run.jsonl` form expected by the project brief.
    """

    args = list(sys.argv[1:] if argv is None else argv)
    known_commands = {"view", "inspect", "export-report"}
    passthrough = {
        "--help",
        "-h",
        "--install-completion",
        "--show-completion",
    }
    if args and args[0] not in known_commands and args[0] not in passthrough and not args[0].startswith("-"):
        args = ["view", *args]
    get_command(app).main(args=args, prog_name="mpcviz")


if __name__ == "__main__":
    main()
