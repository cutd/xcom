from __future__ import annotations

from xindustry.domain.models import Company


def rank_core_companies(companies: list[Company], limit: int = 5) -> list[Company]:
    return sorted(companies, key=_score_key, reverse=True)[:limit]


def _score_key(company: Company) -> tuple[bool, float]:
    if company.score is None:
        return (False, 0.0)
    return (True, company.score.total)
