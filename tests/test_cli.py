import subprocess
import sys
from pathlib import Path

from typer.testing import CliRunner

from xindustry.cli import app


def test_cli_help_shows_app_description():
    runner = CliRunner()

    result = runner.invoke(app, ["--help"])

    assert result.exit_code == 0
    assert "XIndustry alpha discovery tools" in result.output


def test_cli_generates_report(tmp_path: Path):
    runner = CliRunner()
    output = tmp_path / "ai_power_grid.md"

    result = runner.invoke(
        app,
        [
            "generate-report",
            "--seed",
            "data/seeds/ai_power_grid.json",
            "--output",
            str(output),
            "--top-n",
            "3",
        ],
    )

    assert result.exit_code == 0
    assert output.exists()
    assert "AI Power Grid" in output.read_text(encoding="utf-8")


def test_cli_generates_dashboard(tmp_path: Path):
    runner = CliRunner()
    output = tmp_path / "ai_power_grid.html"

    result = runner.invoke(
        app,
        [
            "generate-dashboard",
            "--seed",
            "data/seeds/ai_power_grid.json",
            "--output",
            str(output),
            "--top-n",
            "3",
        ],
    )

    assert result.exit_code == 0
    assert "Wrote dashboard:" in result.output
    assert output.exists()
    assert "Tenbagger Conviction Score" in output.read_text(encoding="utf-8")


def test_cli_module_generates_report(tmp_path: Path):
    output = tmp_path / "ai_power_grid.md"

    result = subprocess.run(
        [
            sys.executable,
            "-m",
            "xindustry.cli",
            "generate-report",
            "--seed",
            "data/seeds/ai_power_grid.json",
            "--output",
            str(output),
            "--top-n",
            "3",
        ],
        check=False,
        capture_output=True,
        text=True,
    )

    assert result.returncode == 0
    assert "Wrote report:" in result.stdout
    assert output.exists()
    assert "AI Power Grid" in output.read_text(encoding="utf-8")
