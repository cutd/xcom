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


def test_scored_zero_companies_rank_before_unscored_companies():
    zero_scored = Company("Zero", "Z", "US", "US", "Segment", ScoreBreakdown(0, 0, 0, 0, 0, 10))
    unscored = Company("Unscored", "U", "US", "US", "Segment")

    assert rank_core_companies([unscored, zero_scored]) == [zero_scored, unscored]
