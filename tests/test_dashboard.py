from pathlib import Path

from xindustry.dashboard.static import render_dashboard
from xindustry.data.fixtures import load_theme_report
from xindustry.domain.models import Company, EvidenceSource, ScoreBreakdown, ThemeReport


def test_dashboard_renders_top_company_cards():
    report = load_theme_report(Path("data/seeds/ai_power_grid.json"))

    html = render_dashboard(report, top_n=3)

    assert "<html" in html
    assert "AI Power Grid" in html
    assert "Tenbagger Conviction Score" in html
    assert "价值错配" in html


def test_dashboard_renders_disclaimer_overview_evidence_and_watchlist():
    report = load_theme_report(Path("data/seeds/ai_power_grid.json"))

    html = render_dashboard(report, top_n=3)

    assert "not investment advice" in html
    assert "Report Overview" in html
    assert "Evidence Details" in html
    assert "Watchlist / Follow-up Questions" in html
    assert "Sample evidence: AI data centers increase power demand" in html
    assert "https://example.com/ai-power-grid-demand" in html
    assert "sample" in html
    assert "Sample evidence used for MVP pipeline validation." in html


def test_dashboard_finds_default_template_outside_project_root(monkeypatch, tmp_path):
    report = load_theme_report(Path("data/seeds/ai_power_grid.json"))
    monkeypatch.chdir(tmp_path)

    html = render_dashboard(report, top_n=1)

    assert "AI Power Grid" in html


def test_dashboard_escapes_untrusted_html_content():
    report = ThemeReport(
        theme_name="<script>alert('theme')</script>",
        thesis="<img src=x onerror=alert('thesis')>",
        companies=[
            Company(
                name="<script>alert('company')</script>",
                ticker="EVIL",
                market="US",
                country="US",
                segment="<img src=x onerror=alert('segment')>",
                score=ScoreBreakdown(
                    market_neglect=80,
                    value_mispricing=80,
                    product_company_strength=80,
                    chain_criticality=80,
                    earnings_elasticity=80,
                    risk_penalty=0,
                ),
                value_mispricing_thesis="<script>alert('value')</script>",
                product_strength="<img src=x onerror=alert('product')>",
                risks=["<img src=x onerror=alert('risk')>"],
            )
        ],
        evidence=[
            EvidenceSource(
                url="https://example.com/<script>alert('url')</script>",
                title="<script>alert('evidence')</script>",
                source_type="<img src=x onerror=alert('source')>",
                confidence=0.5,
                quote="<img src=x onerror=alert('quote')>",
            )
        ],
    )

    html = render_dashboard(report, top_n=1)

    assert "<script" not in html
    assert "<img" not in html
    assert "&lt;script" in html
    assert "&lt;img" in html
