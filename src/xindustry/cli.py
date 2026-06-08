from __future__ import annotations

from pathlib import Path

import typer

from xindustry.dashboard.static import write_dashboard
from xindustry.data.fixtures import load_theme_report
from xindustry.reporting.generator import write_theme_report


app = typer.Typer(help="XIndustry alpha discovery tools")


@app.callback()
def main() -> None:
    """XIndustry alpha discovery tools."""


@app.command("generate-report")
def generate_report(
    seed: Path = typer.Option(..., exists=True, readable=True, help="Path to a seed theme JSON file."),
    output: Path = typer.Option(Path("outputs/reports/theme_report.md"), help="Output Markdown path."),
    top_n: int = typer.Option(5, min=3, max=5, help="Number of core companies to include."),
) -> None:
    report = load_theme_report(seed)
    written = write_theme_report(report, output, top_n=top_n)
    typer.echo(f"Wrote report: {written}")


@app.command("generate-dashboard")
def generate_dashboard(
    seed: Path = typer.Option(..., exists=True, readable=True, help="Path to a seed theme JSON file."),
    output: Path = typer.Option(Path("outputs/dashboard/theme_dashboard.html"), help="Output HTML path."),
    top_n: int = typer.Option(5, min=3, max=5, help="Number of core companies to include."),
) -> None:
    report = load_theme_report(seed)
    written = write_dashboard(report, output, top_n=top_n)
    typer.echo(f"Wrote dashboard: {written}")


if __name__ == "__main__":
    app()
