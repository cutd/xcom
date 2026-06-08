from __future__ import annotations

from pathlib import Path

from jinja2 import Environment, FileSystemLoader

from xindustry.domain.models import ThemeReport
from xindustry.domain.scoring import rank_core_companies


DEFAULT_TEMPLATE_DIR = Path(__file__).resolve().parents[3] / "templates"


def render_dashboard(report: ThemeReport, top_n: int = 5, template_dir: Path | None = None) -> str:
    template_root = template_dir or DEFAULT_TEMPLATE_DIR
    env = Environment(
        loader=FileSystemLoader(str(template_root)),
        autoescape=True,
        trim_blocks=True,
        lstrip_blocks=True,
    )
    template = env.get_template("dashboard.html.j2")
    return template.render(report=report, top_companies=rank_core_companies(report.companies, limit=top_n))


def write_dashboard(report: ThemeReport, output_path: Path, top_n: int = 5) -> Path:
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(render_dashboard(report, top_n=top_n), encoding="utf-8")
    return output_path
