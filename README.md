# Financial Planning Engine

A deterministic, rules-based financial planning engine that transforms a financial snapshot into a transparent, explainable action plan.

## How It Works

1. **Load** a financial profile (JSON) and methodology (YAML)
2. **Compute** derived fields (surplus, debt-to-asset ratio, etc.)
3. **Evaluate** rules top-to-bottom in each state, firing the first match
4. **Transition** to the next state and repeat until no rule matches or a loop is detected
5. **Output** the final state, rules fired, and recommended actions

## Methodology

The included `methodology.yaml` implements a Dave Ramsey–inspired, non-retirement-focused plan with 5 states:

1. **Budget Stabilization** — Ensure income exceeds expenses
2. **Debt Elimination** — Pay off all non-mortgage debt
3. **Emergency Fund** — Save 3–6 months of expenses
4. **Wealth Building** — Invest for retirement, education, mortgage payoff
5. **Optimization** — Maximize investments and enjoy wealth responsibly

## Usage

```bash
pip install -r requirements.txt

# Run with default sample profile
python run.py

# Run with a specific profile
python run.py test_profiles/wealthy.json
```

## Testing

```bash
pytest test_engine.py -v
```

## Web App

### Dev Mode

```bash
# Backend
pip install -r requirements.txt
uvicorn api:app --reload

# Frontend (separate terminal)
cd frontend && npm install && npm run dev
```

The Vite dev server proxies `/api` to `localhost:8000`.

### Docker

```bash
docker compose up --build
```

Open http://localhost:8000.

## Project Structure

- `engine.py` — Rule engine with loop guard
- `derived_fields.py` — Computes fields from raw profile data
- `methodology.yaml` — Financial methodology (states, rules, transitions)
- `run.py` — CLI entry point
- `sample_profile.json` — Default test profile
- `test_profiles/` — Additional test scenarios
- `test_engine.py` — pytest test suite
