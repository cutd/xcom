# XIndustry

XIndustry is an industry-chain alpha discovery MVP. It generates theme reports that identify Top 3/5 core companies with high tenbagger conviction, value mispricing evidence, product/company strength, and explicit risks.

Seed company data is sample data for validating the pipeline. It is not investment advice.

## Sample Seeds

- `data/seeds/ai_power_grid.json`
- `data/seeds/robotics_actuators.json`
- `data/seeds/advanced_packaging.json`

## Setup

```bash
python -m pip install -e ".[dev]"
```

If `python` is not available in your environment, use `python3` or the project virtual environment interpreter:

```bash
python3 -m pip install -e ".[dev]"
.venv/bin/python -m pip install -e ".[dev]"
```

## Generate a Theme Report

```bash
xindustry generate-report \
  --seed data/seeds/ai_power_grid.json \
  --output outputs/reports/ai_power_grid.md \
  --top-n 3
```

When using the local virtual environment directly:

```bash
.venv/bin/xindustry generate-report \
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

When using the local virtual environment directly:

```bash
.venv/bin/xindustry generate-dashboard \
  --seed data/seeds/ai_power_grid.json \
  --output outputs/dashboard/ai_power_grid.html \
  --top-n 3
```

## Verify

```bash
python -m pytest -q
```

If `python` is not available, use:

```bash
python3 -m pytest -q
.venv/bin/python -m pytest -q
```
