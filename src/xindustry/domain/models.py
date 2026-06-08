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
        weighted_score = (
            self.market_neglect * 0.30
            + self.value_mispricing * 0.25
            + self.product_company_strength * 0.20
            + self.chain_criticality * 0.15
            + self.earnings_elasticity * 0.10
            - self.risk_penalty
        )
        return round(min(max(weighted_score, 0), 100), 2)


@dataclass
class Company:
    name: str
    ticker: str
    market: str
    country: str
    segment: str
    score: ScoreBreakdown | None = None
    thesis: str | None = None
    value_mispricing_thesis: str | None = None
    product_strength: str | None = None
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
        from xindustry.domain.scoring import rank_core_companies

        return rank_core_companies(self.companies, limit=limit)
