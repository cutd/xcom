from pathlib import Path

from xindustry.data.fixtures import load_theme_report


def test_load_ai_power_grid_seed():
    report = load_theme_report(Path("data/seeds/ai_power_grid.json"))

    assert report.theme_name == "AI Power Grid"
    assert len(report.companies) >= 5
    assert report.companies[0].score is not None
    assert report.evidence[0].url.startswith("https://")


def test_all_sample_seeds_load_and_disclose_non_advice():
    seed_paths = sorted(Path("data/seeds").glob("*.json"))

    assert len(seed_paths) >= 3
    for seed_path in seed_paths:
        report = load_theme_report(seed_path)
        seed_text = seed_path.read_text(encoding="utf-8")

        assert len(report.companies) >= 3
        assert "sample" in seed_text.lower()
        assert "not investment advice" in seed_text.lower()
