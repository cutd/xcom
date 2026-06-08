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
