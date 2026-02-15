"""FastAPI backend for the financial planning engine."""

from pathlib import Path
from typing import Any, Dict

import yaml
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field, field_validator

from derived_fields import compute_derived_fields
from engine import RuleEngine, RuleEngineError

# ---------------------------------------------------------------------------
# Load methodology once at startup
# ---------------------------------------------------------------------------
_methodology_path = Path(__file__).parent / "methodology.yaml"
with open(_methodology_path) as f:
    _methodology = yaml.safe_load(f)

_engine = RuleEngine(_methodology)
_start_state = _methodology["states"][0]["name"]

# ---------------------------------------------------------------------------
# Pydantic model
# ---------------------------------------------------------------------------

class FinancialProfile(BaseModel):
    monthly_take_home: float = Field(..., ge=0, description="Monthly after-tax income")
    monthly_expenses: float = Field(..., ge=0, description="Monthly expenses")
    total_debt: float = Field(..., ge=0, description="Total non-mortgage debt")
    non_retirement_assets: float = Field(..., ge=0, description="Non-retirement assets")
    emergency_fund_months: float = Field(..., ge=0, description="Months of expenses saved")

# ---------------------------------------------------------------------------
# App
# ---------------------------------------------------------------------------

app = FastAPI(title="Financial Planning Engine")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/api/health")
def health():
    return {"status": "ok"}


@app.post("/api/evaluate")
def evaluate(profile: FinancialProfile):
    raw: Dict[str, Any] = profile.model_dump()
    derived = compute_derived_fields(raw)
    full_profile = {**raw, **derived}

    try:
        result = _engine.evaluate(full_profile, _start_state)
    except RuleEngineError as exc:
        return JSONResponse(status_code=422, content={"detail": str(exc)})

    return result


# ---------------------------------------------------------------------------
# Serve React SPA (must be last)
# ---------------------------------------------------------------------------
_static = Path(__file__).parent / "frontend" / "dist"

if _static.is_dir():
    app.mount("/assets", StaticFiles(directory=_static / "assets"), name="assets")

    @app.get("/{full_path:path}")
    async def spa(request: Request, full_path: str):
        file = _static / full_path
        if file.is_file():
            return FileResponse(file)
        return FileResponse(_static / "index.html")
