# XIndustry Alpha Discovery Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build an MVP that generates产业主题报告, ranks Top 3/5 global core companies by tenbagger conviction, and renders a lightweight static dashboard for review.

**Architecture:** Use a Python package for domain models, scoring, seed data loading, report generation, and CLI orchestration. Persist MVP outputs as JSON and Markdown/HTML files so the system is auditable and easy to replace with real data adapters later. Render the first dashboard as static HTML from generated artifacts instead of introducing a frontend framework.

**Tech Stack:** Python 3.11+, dataclasses, pytest, Typer, Jinja2, Markdown files, JSON fixtures, static HTML/CSS.

---

## File Structure

- Create `pyproject.toml`: package metadata, runtime dependencies, test configuration.
- Create `src/xindustry/__init__.py`: package marker and version.
- Create `src/xindustry/domain/models.py`: core dataclasses for themes, companies, evidence, scoring, reports, and watchlist entries.
- Create `src/xindustry/domain/scoring.py`: tenbagger conviction scoring engine.
- Create `src/xindustry/data/fixtures.py`: JSON fixture loader and repository abstraction.
- Create `src/xindustry/reporting/generator.py`: theme report assembly and Markdown rendering.
- Create `src/xindustry/dashboard/static.py`: static dashboard HTML renderer.
- Create `src/xindustry/cli.py`: command line entrypoint.
- Create `templates/theme_report.md.j2`: Markdown report template.
- Create `templates/dashboard.html.j2`: static dashboard template.
- Create `data/seeds/ai_power_grid.json`: seed theme, chain segments, evidence, and company examples.
- Create `tests/test_models.py`: model behavior tests.
- Create `tests/test_scoring.py`: scoring tests.
- Create `tests/test_fixtures.py`: seed data loading tests.
- Create `tests/test_reporting.py`: report generation tests.
- Create `tests/test_cli.py`: CLI smoke test.
- Modify `README.md`: MVP usage and verification commands.
- Modify `.gitignore`: add Python cache and generated output folders.

## Task 1: Python Project Scaffold

**Files:**
- Create: `pyproject.toml`
- Create: `src/xindustry/__init__.py`
- Create: `tests/test_package.py`
- Modify: `.gitignore`

- [ ] **Step 1: Write failing package import test**

```python
# tests/test_package.py
import xindustry


def test_package_exposes_version():
    assert isinstance(xindustry.__version__, str)
    assert xindustry.__version__
```

- [ ] **Step 2: Run test to verify it fails**

Run: `python -m pytest tests/test_package.py -q`

Expected: FAIL with `ModuleNotFoundError: No module named 'xindustry'`.

- [ ] **Step 3: Create package configuration**

```toml
# pyproject.toml
[build-system]
requires = ["setuptools>=69", "wheel"]
build-backend = "setuptools.build_meta"

[project]
name = "xindustry"
version = "0.1.0"
description = "Industry-chain alpha discovery research system"
readme = "README.md"
requires-python = ">=3.11"
dependencies = [
  "jinja2>=3.1",
  "typer>=0.12",
]

[project.optional-dependencies]
dev = [
  "pytest>=8.0",
]

[project.scripts]
xindustry = "xindustry.cli:app"

[tool.setuptools.packages.find]
where = ["src"]

[tool.pytest.ini_options]
testpaths = ["tests"]
pythonpath = ["src"]
```

```python
# src/xindustry/__init__.py
__version__ = "0.1.0"
```

```gitignore
.superpowers/
.pytest_cache/
__pycache__/
*.pyc
.venv/
dist/
build/
*.egg-info/
outputs/
```

- [ ] **Step 4: Install package and verify test passes**

Run: `python -m pip install -e ".[dev]" && python -m pytest tests/test_package.py -q`

Expected: PASS.

## Task 2: Domain Models

**Files:**
- Create: `src/xindustry/domain/models.py`
- Create: `src/xindustry/domain/__init__.py`
- Create: `tests/test_models.py`

- [ ] **Step 1: Write model tests**

```python
# tests/test_models.py
from xindustry.domain.models import Company, EvidenceSource, ScoreBreakdown, ThemeReport


def test_score_breakdown_applies_risk_penalty():
    score = ScoreBreakdown(
        market_neglect=80,
        value_mispricing=90,
        product_company_strength=85,
        chain_criticality=70,
        earnings_elasticity=60,
        risk_penalty=10,
    )

    assert score.total == 73.0


def test_theme_report_returns_top_core_companies():
    report = ThemeReport(
        theme_name="AI Power Grid",
        thesis="AI data centers increase power infrastructure demand.",
        companies=[
            Company(name="Core A", ticker="AAA", market="US", country="United States", segment="Cooling"),
            Company(name="Core B", ticker="BBB", market="JP", country="Japan", segment="Power"),
            Company(name="Core C", ticker="CCC", market="HK", country="China", segment="Components"),
            Company(name="Core D", ticker="DDD", market="EU", country="Germany", segment="Equipment"),
        ],
        evidence=[
            EvidenceSource(url="https://example.com/a", title="Source A", source_type="news", confidence=0.8)
        ],
    )

    assert [company.name for company in report.top_companies(limit=3)] == ["Core A", "Core B", "Core C"]
```

- [ ] **Step 2: Run tests to verify they fail**

Run: `python -m pytest tests/test_models.py -q`

Expected: FAIL with missing model imports.

- [ ] **Step 3: Implement dataclasses**

```python
# src/xindustry/domain/models.py
from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(frozen=True)
class EvidenceSource:
    url: str
    title: str
    source_type: str
    confidence: float
    published_at: str | None = None
    captured_at: str | None = None
    quote: str | None = None


@dataclass(frozen=True)
class ScoreBreakdown:
    market_neglect: float
    value_mispricing: float
    product_company_strength: float
    chain_criticality: float
    earnings_elasticity: float
    risk_penalty: float

    @property
    def total(self) -> float:
        weighted = (
            self.market_neglect * 0.30
            + self.value_mispricing * 0.25
            + self.product_company_strength * 0.20
            + self.chain_criticality * 0.15
            + self.earnings_elasticity * 0.10
            - self.risk_penalty
        )
        return round(max(0.0, min(100.0, weighted)), 2)


@dataclass
class Company:
    name: str
    ticker: str
    market: str
    country: str
    segment: str
    score: ScoreBreakdown | None = None
    thesis: str = ""
    value_mispricing_thesis: str = ""
    product_strength: str = ""
    risks: list[str] = field(default_factory=list)
    evidence_urls: list[str] = field(default_factory=list)


@dataclass
class ThemeReport:
    theme_name: str
    thesis: str
    companies: list[Company]
    evidence: list[EvidenceSource]
    chain_segments: list[str] = field(default_factory=list)

    def top_companies(self, limit: int = 5) -> list[Company]:
        return sorted(
            self.companies,
            key=lambda company: company.score.total if company.score else 0,
            reverse=True,
        )[:limit]
```

```python
# src/xindustry/domain/__init__.py
from xindustry.domain.models import Company, EvidenceSource, ScoreBreakdown, ThemeReport

__all__ = ["Company", "EvidenceSource", "ScoreBreakdown", "ThemeReport"]
```

- [ ] **Step 4: Run model tests**

Run: `python -m pytest tests/test_models.py -q`

Expected: PASS.

## Task 3: Seed Fixture Repository

**Files:**
- Create: `data/seeds/ai_power_grid.json`
- Create: `src/xindustry/data/__init__.py`
- Create: `src/xindustry/data/fixtures.py`
- Create: `tests/test_fixtures.py`

- [ ] **Step 1: Write fixture loading test**

```python
# tests/test_fixtures.py
from pathlib import Path

from xindustry.data.fixtures import load_theme_report


def test_load_ai_power_grid_seed():
    report = load_theme_report(Path("data/seeds/ai_power_grid.json"))

    assert report.theme_name == "AI Power Grid"
    assert len(report.companies) >= 5
    assert report.companies[0].score is not None
    assert report.evidence[0].url.startswith("https://")
```

- [ ] **Step 2: Run test to verify it fails**

Run: `python -m pytest tests/test_fixtures.py -q`

Expected: FAIL with missing fixture loader or missing seed data.

- [ ] **Step 3: Add realistic seed data**

Use a small synthetic seed dataset. Company names can be illustrative in MVP seed data, but must be marked as sample data inside the fixture.

```json
{
  "theme_name": "AI Power Grid",
  "thesis": "AI data center growth increases demand for power equipment, cooling, grid hardware, and energy infrastructure.",
  "chain_segments": ["Grid equipment", "Backup power", "Liquid cooling", "Power semiconductors", "Thermal components"],
  "evidence": [
    {
      "url": "https://example.com/ai-power-grid-demand",
      "title": "Sample evidence: AI data centers increase power demand",
      "source_type": "sample",
      "confidence": 0.7,
      "quote": "Sample evidence used for MVP pipeline validation."
    }
  ],
  "companies": [
    {
      "name": "Sample Grid Components",
      "ticker": "SGC",
      "market": "US",
      "country": "United States",
      "segment": "Grid equipment",
      "thesis": "Small-cap supplier with exposure to grid upgrade components.",
      "value_mispricing_thesis": "Current market cap reflects legacy electrical components more than AI grid demand optionality.",
      "product_strength": "Niche products with utility customer validation.",
      "risks": ["Sample data", "Customer concentration"],
      "evidence_urls": ["https://example.com/ai-power-grid-demand"],
      "score": {
        "market_neglect": 86,
        "value_mispricing": 88,
        "product_company_strength": 78,
        "chain_criticality": 72,
        "earnings_elasticity": 68,
        "risk_penalty": 9
      }
    }
  ]
}
```

Use this complete seed file:

```json
{
  "theme_name": "AI Power Grid",
  "thesis": "AI data center growth increases demand for power equipment, cooling, grid hardware, and energy infrastructure.",
  "chain_segments": ["Grid equipment", "Backup power", "Liquid cooling", "Power semiconductors", "Thermal components"],
  "evidence": [
    {
      "url": "https://example.com/ai-power-grid-demand",
      "title": "Sample evidence: AI data centers increase power demand",
      "source_type": "sample",
      "confidence": 0.7,
      "quote": "Sample evidence used for MVP pipeline validation."
    },
    {
      "url": "https://example.com/liquid-cooling-components",
      "title": "Sample evidence: liquid cooling component bottlenecks",
      "source_type": "sample",
      "confidence": 0.65,
      "quote": "Sample evidence used for product strength validation."
    }
  ],
  "companies": [
    {
      "name": "Sample Grid Components",
      "ticker": "SGC",
      "market": "US",
      "country": "United States",
      "segment": "Grid equipment",
      "thesis": "Small-cap supplier with exposure to grid upgrade components.",
      "value_mispricing_thesis": "Current market cap reflects legacy electrical components more than AI grid demand optionality.",
      "product_strength": "Niche products with utility customer validation.",
      "risks": ["Sample data", "Customer concentration"],
      "evidence_urls": ["https://example.com/ai-power-grid-demand"],
      "score": {
        "market_neglect": 86,
        "value_mispricing": 88,
        "product_company_strength": 78,
        "chain_criticality": 72,
        "earnings_elasticity": 68,
        "risk_penalty": 9
      }
    },
    {
      "name": "Sample Thermal Systems",
      "ticker": "STS",
      "market": "JP",
      "country": "Japan",
      "segment": "Liquid cooling",
      "thesis": "Thermal component supplier tied to high-density data center cooling needs.",
      "value_mispricing_thesis": "Market still values the company as an industrial parts vendor despite a possible AI cooling mix shift.",
      "product_strength": "Precision thermal products with reliability requirements and customer qualification barriers.",
      "risks": ["Sample data", "AI revenue share not proven"],
      "evidence_urls": ["https://example.com/liquid-cooling-components"],
      "score": {
        "market_neglect": 82,
        "value_mispricing": 84,
        "product_company_strength": 86,
        "chain_criticality": 76,
        "earnings_elasticity": 64,
        "risk_penalty": 8
      }
    },
    {
      "name": "Sample Backup Power",
      "ticker": "SBP",
      "market": "HK",
      "country": "China",
      "segment": "Backup power",
      "thesis": "Backup power supplier with optionality from data center reliability requirements.",
      "value_mispricing_thesis": "Legacy power business masks potential demand from AI infrastructure customers.",
      "product_strength": "Integrated power products with service and maintenance capability.",
      "risks": ["Sample data", "Margin pressure"],
      "evidence_urls": ["https://example.com/ai-power-grid-demand"],
      "score": {
        "market_neglect": 78,
        "value_mispricing": 80,
        "product_company_strength": 74,
        "chain_criticality": 70,
        "earnings_elasticity": 72,
        "risk_penalty": 10
      }
    },
    {
      "name": "Sample Power Semis",
      "ticker": "SPS",
      "market": "EU",
      "country": "Germany",
      "segment": "Power semiconductors",
      "thesis": "Power semiconductor vendor exposed to efficiency upgrades in data center power systems.",
      "value_mispricing_thesis": "Current valuation reflects cyclical semiconductor weakness more than AI power efficiency demand.",
      "product_strength": "Power device portfolio with industrial qualification history.",
      "risks": ["Sample data", "Cyclical inventory risk"],
      "evidence_urls": ["https://example.com/ai-power-grid-demand"],
      "score": {
        "market_neglect": 72,
        "value_mispricing": 75,
        "product_company_strength": 80,
        "chain_criticality": 73,
        "earnings_elasticity": 66,
        "risk_penalty": 11
      }
    },
    {
      "name": "Sample Utility Services",
      "ticker": "SUS",
      "market": "US",
      "country": "United States",
      "segment": "Grid services",
      "thesis": "Service provider supporting grid upgrades and data center interconnection work.",
      "value_mispricing_thesis": "The market may not fully assign value to AI-driven grid service backlog growth.",
      "product_strength": "Operational footprint and service crews create delivery capacity.",
      "risks": ["Sample data", "Labor availability"],
      "evidence_urls": ["https://example.com/ai-power-grid-demand"],
      "score": {
        "market_neglect": 65,
        "value_mispricing": 70,
        "product_company_strength": 68,
        "chain_criticality": 62,
        "earnings_elasticity": 60,
        "risk_penalty": 7
      }
    }
  ]
}
```

- [ ] **Step 4: Implement loader**

```python
# src/xindustry/data/fixtures.py
from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from xindustry.domain.models import Company, EvidenceSource, ScoreBreakdown, ThemeReport


def load_theme_report(path: Path) -> ThemeReport:
    payload = json.loads(path.read_text(encoding="utf-8"))
    return ThemeReport(
        theme_name=payload["theme_name"],
        thesis=payload["thesis"],
        chain_segments=list(payload.get("chain_segments", [])),
        evidence=[_evidence(item) for item in payload.get("evidence", [])],
        companies=[_company(item) for item in payload.get("companies", [])],
    )


def _evidence(item: dict[str, Any]) -> EvidenceSource:
    return EvidenceSource(
        url=item["url"],
        title=item["title"],
        source_type=item["source_type"],
        confidence=float(item["confidence"]),
        published_at=item.get("published_at"),
        captured_at=item.get("captured_at"),
        quote=item.get("quote"),
    )


def _company(item: dict[str, Any]) -> Company:
    score_payload = item["score"]
    return Company(
        name=item["name"],
        ticker=item["ticker"],
        market=item["market"],
        country=item["country"],
        segment=item["segment"],
        thesis=item.get("thesis", ""),
        value_mispricing_thesis=item.get("value_mispricing_thesis", ""),
        product_strength=item.get("product_strength", ""),
        risks=list(item.get("risks", [])),
        evidence_urls=list(item.get("evidence_urls", [])),
        score=ScoreBreakdown(**score_payload),
    )
```

```python
# src/xindustry/data/__init__.py
from xindustry.data.fixtures import load_theme_report

__all__ = ["load_theme_report"]
```

- [ ] **Step 5: Run fixture test**

Run: `python -m pytest tests/test_fixtures.py -q`

Expected: PASS.

## Task 4: Tenbagger Scoring Engine

**Files:**
- Create: `src/xindustry/domain/scoring.py`
- Create: `tests/test_scoring.py`

- [ ] **Step 1: Write scoring tests**

```python
# tests/test_scoring.py
from xindustry.domain.models import Company, ScoreBreakdown
from xindustry.domain.scoring import rank_core_companies


def test_rank_core_companies_returns_top_three_by_score():
    companies = [
        Company("A", "A", "US", "US", "Segment", ScoreBreakdown(90, 90, 90, 90, 90, 5)),
        Company("B", "B", "US", "US", "Segment", ScoreBreakdown(70, 70, 70, 70, 70, 5)),
        Company("C", "C", "US", "US", "Segment", ScoreBreakdown(80, 80, 80, 80, 80, 5)),
        Company("D", "D", "US", "US", "Segment", ScoreBreakdown(60, 60, 60, 60, 60, 5)),
    ]

    ranked = rank_core_companies(companies, limit=3)

    assert [company.ticker for company in ranked] == ["A", "C", "B"]


def test_unscored_companies_rank_last():
    scored = Company("Scored", "S", "US", "US", "Segment", ScoreBreakdown(80, 80, 80, 80, 80, 5))
    unscored = Company("Unscored", "U", "US", "US", "Segment")

    assert rank_core_companies([unscored, scored]) == [scored, unscored]
```

- [ ] **Step 2: Run test to verify it fails**

Run: `python -m pytest tests/test_scoring.py -q`

Expected: FAIL with missing scoring module.

- [ ] **Step 3: Implement ranking**

```python
# src/xindustry/domain/scoring.py
from __future__ import annotations

from xindustry.domain.models import Company


def rank_core_companies(companies: list[Company], limit: int = 5) -> list[Company]:
    return sorted(companies, key=_score_value, reverse=True)[:limit]


def _score_value(company: Company) -> float:
    if company.score is None:
        return 0.0
    return company.score.total
```

- [ ] **Step 4: Run scoring tests**

Run: `python -m pytest tests/test_scoring.py -q`

Expected: PASS.

## Task 5: Markdown Report Generator

**Files:**
- Create: `templates/theme_report.md.j2`
- Create: `src/xindustry/reporting/__init__.py`
- Create: `src/xindustry/reporting/generator.py`
- Create: `tests/test_reporting.py`

- [ ] **Step 1: Write report generation test**

```python
# tests/test_reporting.py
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
```

- [ ] **Step 2: Run test to verify it fails**

Run: `python -m pytest tests/test_reporting.py -q`

Expected: FAIL with missing reporting module.

- [ ] **Step 3: Create Markdown template**

```jinja
# {{ report.theme_name }}

## 一页结论

{{ report.thesis }}

## 产业链拆解

{% for segment in report.chain_segments %}
- {{ segment }}
{% endfor %}

## 核心公司 Top {{ top_companies | length }}

| 公司 | Ticker | 市场 | 环节 | Tenbagger Conviction Score |
| --- | --- | --- | --- | --- |
{% for company in top_companies %}
| {{ company.name }} | {{ company.ticker }} | {{ company.market }} | {{ company.segment }} | {{ company.score.total if company.score else 0 }} |
{% endfor %}

## 公司卡片

{% for company in top_companies %}
### {{ company.name }} ({{ company.ticker }})

- 市场：{{ company.market }} / {{ company.country }}
- 链路环节：{{ company.segment }}
- 入选理由：{{ company.thesis }}
- 价值错配：{{ company.value_mispricing_thesis }}
- 产品和公司能力：{{ company.product_strength }}
- 风险：{{ company.risks | join("；") }}
- 证据：{{ company.evidence_urls | join("；") }}

{% endfor %}

## 证据与不确定性

{% for evidence in report.evidence %}
- {{ evidence.title }}：{{ evidence.url }}，置信度 {{ evidence.confidence }}
{% endfor %}
```

- [ ] **Step 4: Implement report renderer**

```python
# src/xindustry/reporting/generator.py
from __future__ import annotations

from pathlib import Path

from jinja2 import Environment, FileSystemLoader, select_autoescape

from xindustry.domain.models import ThemeReport
from xindustry.domain.scoring import rank_core_companies


def render_theme_report(report: ThemeReport, top_n: int = 5, template_dir: Path | None = None) -> str:
    template_root = template_dir or Path("templates")
    env = Environment(
        loader=FileSystemLoader(str(template_root)),
        autoescape=select_autoescape(disabled_extensions=("md",)),
        trim_blocks=True,
        lstrip_blocks=True,
    )
    template = env.get_template("theme_report.md.j2")
    return template.render(report=report, top_companies=rank_core_companies(report.companies, limit=top_n))


def write_theme_report(report: ThemeReport, output_path: Path, top_n: int = 5) -> Path:
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(render_theme_report(report, top_n=top_n), encoding="utf-8")
    return output_path
```

```python
# src/xindustry/reporting/__init__.py
from xindustry.reporting.generator import render_theme_report, write_theme_report

__all__ = ["render_theme_report", "write_theme_report"]
```

- [ ] **Step 5: Run reporting tests**

Run: `python -m pytest tests/test_reporting.py -q`

Expected: PASS.

## Task 6: CLI Report Generation

**Files:**
- Create: `src/xindustry/cli.py`
- Create: `tests/test_cli.py`

- [ ] **Step 1: Write CLI smoke test**

```python
# tests/test_cli.py
from pathlib import Path

from typer.testing import CliRunner

from xindustry.cli import app


def test_cli_generates_report(tmp_path):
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
```

- [ ] **Step 2: Run CLI test to verify it fails**

Run: `python -m pytest tests/test_cli.py -q`

Expected: FAIL with missing CLI module.

- [ ] **Step 3: Implement CLI**

```python
# src/xindustry/cli.py
from __future__ import annotations

from pathlib import Path

import typer

from xindustry.data.fixtures import load_theme_report
from xindustry.reporting.generator import write_theme_report

app = typer.Typer(help="XIndustry alpha discovery tools")


@app.command("generate-report")
def generate_report(
    seed: Path = typer.Option(..., exists=True, readable=True, help="Path to a seed theme JSON file."),
    output: Path = typer.Option(Path("outputs/reports/theme_report.md"), help="Output Markdown path."),
    top_n: int = typer.Option(5, min=3, max=5, help="Number of core companies to include."),
) -> None:
    report = load_theme_report(seed)
    written = write_theme_report(report, output, top_n=top_n)
    typer.echo(f"Wrote report: {written}")
```

- [ ] **Step 4: Run CLI test and manual command**

Run: `python -m pytest tests/test_cli.py -q`

Expected: PASS.

Run: `python -m xindustry.cli generate-report --seed data/seeds/ai_power_grid.json --output outputs/reports/ai_power_grid.md --top-n 3`

Expected: command writes `outputs/reports/ai_power_grid.md`.

## Task 7: Static Dashboard

**Files:**
- Create: `templates/dashboard.html.j2`
- Create: `src/xindustry/dashboard/__init__.py`
- Create: `src/xindustry/dashboard/static.py`
- Modify: `src/xindustry/cli.py`
- Create: `tests/test_dashboard.py`

- [ ] **Step 1: Write dashboard test**

```python
# tests/test_dashboard.py
from pathlib import Path

from xindustry.dashboard.static import render_dashboard
from xindustry.data.fixtures import load_theme_report


def test_dashboard_renders_top_company_cards():
    report = load_theme_report(Path("data/seeds/ai_power_grid.json"))

    html = render_dashboard(report, top_n=3)

    assert "<html" in html
    assert "AI Power Grid" in html
    assert "Tenbagger Conviction Score" in html
    assert "价值错配" in html
```

- [ ] **Step 2: Run test to verify it fails**

Run: `python -m pytest tests/test_dashboard.py -q`

Expected: FAIL with missing dashboard module.

- [ ] **Step 3: Create dashboard template**

```html
<!doctype html>
<html lang="zh-CN">
<head>
  <meta charset="utf-8">
  <title>{{ report.theme_name }} - XIndustry</title>
  <style>
    body { font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif; margin: 40px; background: #f8fafc; color: #0f172a; }
    .card { background: white; border: 1px solid #e2e8f0; border-radius: 14px; padding: 18px; margin: 16px 0; }
    .score { font-size: 28px; font-weight: 700; color: #0f766e; }
    .muted { color: #64748b; }
  </style>
</head>
<body>
  <h1>{{ report.theme_name }}</h1>
  <p>{{ report.thesis }}</p>
  <h2>核心公司 Top {{ top_companies | length }}</h2>
  {% for company in top_companies %}
  <section class="card">
    <h3>{{ company.name }} <span class="muted">{{ company.ticker }}</span></h3>
    <div class="score">Tenbagger Conviction Score: {{ company.score.total if company.score else 0 }}</div>
    <p><strong>链路环节：</strong>{{ company.segment }}</p>
    <p><strong>价值错配：</strong>{{ company.value_mispricing_thesis }}</p>
    <p><strong>产品和公司能力：</strong>{{ company.product_strength }}</p>
    <p><strong>风险：</strong>{{ company.risks | join("；") }}</p>
  </section>
  {% endfor %}
</body>
</html>
```

- [ ] **Step 4: Implement renderer and CLI command**

```python
# src/xindustry/dashboard/static.py
from __future__ import annotations

from pathlib import Path

from jinja2 import Environment, FileSystemLoader, select_autoescape

from xindustry.domain.models import ThemeReport
from xindustry.domain.scoring import rank_core_companies


def render_dashboard(report: ThemeReport, top_n: int = 5, template_dir: Path | None = None) -> str:
    template_root = template_dir or Path("templates")
    env = Environment(
        loader=FileSystemLoader(str(template_root)),
        autoescape=select_autoescape(enabled_extensions=("html",)),
        trim_blocks=True,
        lstrip_blocks=True,
    )
    template = env.get_template("dashboard.html.j2")
    return template.render(report=report, top_companies=rank_core_companies(report.companies, limit=top_n))


def write_dashboard(report: ThemeReport, output_path: Path, top_n: int = 5) -> Path:
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(render_dashboard(report, top_n=top_n), encoding="utf-8")
    return output_path
```

```python
# src/xindustry/dashboard/__init__.py
from xindustry.dashboard.static import render_dashboard, write_dashboard

__all__ = ["render_dashboard", "write_dashboard"]
```

Add this command to `src/xindustry/cli.py`:

```python
from xindustry.dashboard.static import write_dashboard


@app.command("generate-dashboard")
def generate_dashboard(
    seed: Path = typer.Option(..., exists=True, readable=True, help="Path to a seed theme JSON file."),
    output: Path = typer.Option(Path("outputs/dashboard/theme_dashboard.html"), help="Output HTML path."),
    top_n: int = typer.Option(5, min=3, max=5, help="Number of core companies to include."),
) -> None:
    report = load_theme_report(seed)
    written = write_dashboard(report, output, top_n=top_n)
    typer.echo(f"Wrote dashboard: {written}")
```

- [ ] **Step 5: Run dashboard tests**

Run: `python -m pytest tests/test_dashboard.py -q`

Expected: PASS.

## Task 8: README and Full Verification

**Files:**
- Modify: `README.md`

- [ ] **Step 1: Update README**

```markdown
# xcom

XIndustry is an industry-chain alpha discovery MVP. It generates theme reports that identify Top 3/5 core companies with high tenbagger conviction, value mispricing evidence, product/company strength, and explicit risks.

## Setup

```bash
python -m pip install -e ".[dev]"
```

## Generate a Theme Report

```bash
xindustry generate-report \
  --seed data/seeds/ai_power_grid.json \
  --output outputs/reports/ai_power_grid.md \
  --top-n 3
```

## Generate a Static Dashboard

```bash
xindustry generate-dashboard \
  --seed data/seeds/ai_power_grid.json \
  --output outputs/dashboard/ai_power_grid.html \
  --top-n 3
```

## Verify

```bash
python -m pytest -q
```
```

- [ ] **Step 2: Run full test suite**

Run: `python -m pytest -q`

Expected: all tests pass.

- [ ] **Step 3: Generate sample artifacts**

Run:

```bash
xindustry generate-report --seed data/seeds/ai_power_grid.json --output outputs/reports/ai_power_grid.md --top-n 3
xindustry generate-dashboard --seed data/seeds/ai_power_grid.json --output outputs/dashboard/ai_power_grid.html --top-n 3
```

Expected:

- `outputs/reports/ai_power_grid.md` exists and includes Top 3 core companies.
- `outputs/dashboard/ai_power_grid.html` exists and includes company cards with tenbagger conviction score and value mispricing thesis.

## Execution Notes

- Do not create git commits unless the user explicitly asks for commits.
- First implementation should use seed data only. Real public data adapters should be added after the MVP pipeline and scoring contract are stable.
- Seed companies are sample data for pipeline validation, not investment recommendations.
- Every generated report must preserve risks and evidence references; never present scores as automatic buy or sell advice.
