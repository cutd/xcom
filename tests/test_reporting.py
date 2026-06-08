from pathlib import Path

from xindustry.data.fixtures import load_theme_report
from xindustry.reporting.generator import render_theme_report


def test_render_theme_report_contains_top_companies():
    report = load_theme_report(Path("data/seeds/ai_power_grid.json"))

    markdown = render_theme_report(report, top_n=3)

    assert "# AI Power Grid" in markdown
    assert "Tenbagger Conviction Score" in markdown
    assert "价值错配" in markdown
    assert markdown.count("## 公司卡片") == 1


def test_render_theme_report_discloses_sample_data_and_evidence_details():
    report = load_theme_report(Path("data/seeds/ai_power_grid.json"))

    markdown = render_theme_report(report, top_n=3)

    assert "not investment advice" in markdown
    assert "source_type" in markdown
    assert "published_at" in markdown
    assert "captured_at" in markdown
    assert "quote" in markdown
    assert "Sample evidence used for MVP pipeline validation." in markdown


def test_render_theme_report_limits_company_cards_to_top_n():
    report = load_theme_report(Path("data/seeds/ai_power_grid.json"))

    markdown = render_theme_report(report, top_n=3)

    assert markdown.count("### Sample ") == 3
    assert "Sample Grid Components" in markdown
    assert "Sample Thermal Systems" in markdown
    assert "Sample Backup Power" in markdown
    assert "Sample Utility Services" not in markdown


def test_render_theme_report_finds_default_template_outside_project_root(monkeypatch, tmp_path):
    report = load_theme_report(Path("data/seeds/ai_power_grid.json"))
    monkeypatch.chdir(tmp_path)

    markdown = render_theme_report(report, top_n=1)

    assert "# AI Power Grid" in markdown
