# Financial Planning Engine

A deterministic, rules-based financial planning engine that transforms a financial snapshot into a transparent, explainable action plan.

## How It Works

1. **Load** a financial profile (JSON) and methodology (YAML from `data/`)
2. **Compute** derived fields (surplus, debt-to-asset ratio, etc.)
3. **Evaluate** rules top-to-bottom per state, firing the first match
4. **Transition** to the next state and repeat until no rule matches or a loop guard fires
5. **Output** the final state, rules fired, actions, `state_path`, and `trace`

## Methodology

The included `data/methodology.yaml` implements a Dave Ramsey–inspired, non-retirement-focused plan with 5 states:

1. **Budget Stabilization** — Ensure income exceeds expenses
2. **Debt Elimination** — Pay off all non-mortgage debt
3. **Emergency Fund** — Save 3–6 months of expenses
4. **Wealth Building** — Invest for retirement, education, mortgage payoff
5. **Optimization** — Maximize investments and enjoy wealth responsibly

Methodology files are schema-validated at startup and must define:
- `version` (currently `"1.0"`)
- `start_state`
- `states` with valid rules (`id`, `when`, `actions`, `next_state`)

## Usage

```bash
pip install -r requirements.txt

# CLI with default data/sample_profile.json
python backend/run.py

# CLI with custom profile
python backend/run.py path/to/profile.json
```

```bash
# Dev server
uvicorn backend.api:app --reload
```

## Testing

```bash
pytest tests -v
```

## Web App

### Dev Mode

```bash
# Backend
pip install -r requirements.txt
uvicorn backend.api:app --reload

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

- `backend/` — deterministic engine, loader, planner service, API, and CLI
- `data/` — methodology YAML, sample profile, and test profiles
- `frontend/` — Vite-based SPA
- `tests/` — Pytest suites (`tests/backend`, `tests/api`, `tests/utils`)
