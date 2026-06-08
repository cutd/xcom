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

    assert score.total == 70.0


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


def test_theme_report_top_companies_ranks_scored_zero_before_unscored():
    zero_scored = Company(
        name="Zero Scored",
        ticker="ZERO",
        market="US",
        country="United States",
        segment="Power",
        score=ScoreBreakdown(0, 0, 0, 0, 0, 10),
    )
    unscored = Company(
        name="Unscored",
        ticker="NONE",
        market="US",
        country="United States",
        segment="Power",
    )
    report = ThemeReport(
        theme_name="AI Power Grid",
        thesis="AI data centers increase power infrastructure demand.",
        companies=[unscored, zero_scored],
        evidence=[],
    )

    assert report.top_companies() == [zero_scored, unscored]
