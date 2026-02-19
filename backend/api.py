"""FastAPI backend for the financial planning engine."""

from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from .engine import RuleEngineError
from .planner_service import PlannerService

# ---------------------------------------------------------------------------
# Load methodology once at startup
# ---------------------------------------------------------------------------
REPO_ROOT = Path(__file__).resolve().parents[1]
_methodology_path = REPO_ROOT / "data" / "methodology.yaml"
_planner = PlannerService(_methodology_path)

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
    try:
        result = _planner.evaluate_profile(profile.model_dump())
    except RuleEngineError as exc:
        return JSONResponse(status_code=422, content={"detail": str(exc)})

    return result


# ---------------------------------------------------------------------------
# Serve React SPA (must be last)
# ---------------------------------------------------------------------------
_static = REPO_ROOT / "frontend" / "dist"

if _static.is_dir():
    app.mount("/assets", StaticFiles(directory=_static / "assets"), name="assets")

    @app.get("/{full_path:path}")
    async def spa(request: Request, full_path: str):
        file = _static / full_path
        if file.is_file():
            return FileResponse(file)
        return FileResponse(_static / "index.html")
