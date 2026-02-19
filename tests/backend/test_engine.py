"""Tests for the financial planning engine."""

import pytest
import yaml
from pathlib import Path

from backend.engine import RuleEngine, RuleEngineError
from backend.derived_fields import compute_derived_fields


@pytest.fixture
def methodology():
    repo_root = Path(__file__).resolve().parents[2]
    with open(repo_root / "data" / "methodology.yaml") as f:
        return yaml.safe_load(f)


@pytest.fixture
def engine(methodology):
    return RuleEngine(methodology)


def make_profile(take_home=6000, expenses=4500, debt=42000, assets=8000, ef_months=0):
    profile = {
        "monthly_take_home": take_home,
        "monthly_expenses": expenses,
        "total_debt": debt,
        "non_retirement_assets": assets,
        "emergency_fund_months": ef_months,
    }
    profile.update(compute_derived_fields(profile))
    return profile


# --- Derived fields ---

class TestDerivedFields:
    def test_surplus(self):
        d = compute_derived_fields({"monthly_take_home": 6000, "monthly_expenses": 4500, "total_debt": 0, "non_retirement_assets": 1})
        assert d["monthly_surplus"] == 1500

    def test_deficit(self):
        d = compute_derived_fields({"monthly_take_home": 3000, "monthly_expenses": 4000, "total_debt": 0, "non_retirement_assets": 1})
        assert d["monthly_surplus"] == -1000
        assert d["is_in_deficit"] is True

    def test_div_by_zero(self):
        d = compute_derived_fields({"monthly_take_home": 5000, "monthly_expenses": 3000, "total_debt": 10000, "non_retirement_assets": 0})
        assert d["debt_to_asset_ratio"] == float("inf")

    def test_no_deficit(self):
        d = compute_derived_fields({"monthly_take_home": 5000, "monthly_expenses": 3000, "total_debt": 0, "non_retirement_assets": 1})
        assert d["is_in_deficit"] is False


# --- State transitions ---

class TestStateTransitions:
    def test_deficit_stays_in_budget_stabilization(self, engine):
        """Deficit profile should fire BS-001 and stop (loop guard)."""
        profile = make_profile(take_home=3000, expenses=4000, debt=20000, assets=2000)
        result = engine.evaluate(profile, "Budget Stabilization")
        assert result["final_state"] == "Budget Stabilization"
        assert "BS-001" in result["rules_fired"]

    def test_surplus_with_high_debt(self, engine):
        """Surplus but debt > assets: BS-002 → DE-002 (loop guard stops)."""
        profile = make_profile(take_home=6000, expenses=4500, debt=42000, assets=8000)
        result = engine.evaluate(profile, "Budget Stabilization")
        assert "BS-002" in result["rules_fired"]
        assert "DE-002" in result["rules_fired"]
        assert result["final_state"] == "Debt Elimination"

    def test_can_pay_debt(self, engine):
        """Assets >= debt: BS-002 → DE-003 → EF-001 (loop guard stops)."""
        profile = make_profile(take_home=7000, expenses=4000, debt=10000, assets=25000, ef_months=0)
        result = engine.evaluate(profile, "Budget Stabilization")
        assert "DE-003" in result["rules_fired"]
        assert "EF-001" in result["rules_fired"]

    def test_debt_free_no_ef(self, engine):
        """No debt, no EF: BS-002 → DE-001 (0 <= assets) → EF-001 (loop guard stops)."""
        profile = make_profile(take_home=5000, expenses=3500, debt=0, assets=15000, ef_months=1)
        result = engine.evaluate(profile, "Budget Stabilization")
        assert "DE-001" in result["rules_fired"]
        assert "EF-001" in result["rules_fired"]

    def test_wealthy(self, engine):
        """No debt, full EF: reaches Optimization."""
        profile = make_profile(take_home=15000, expenses=6000, debt=0, assets=200000, ef_months=6)
        result = engine.evaluate(profile, "Budget Stabilization")
        assert result["final_state"] == "Optimization"
        assert "WB-001" in result["rules_fired"]
        assert "OP-001" in result["rules_fired"]
        assert result["state_path"][0] == "Budget Stabilization"
        assert all("matched_conditions" in step for step in result["trace"])


# --- Loop guard ---

class TestLoopGuard:
    def test_self_loop_prevented(self, engine):
        """BS-001 loops to Budget Stabilization; guard should fire only once."""
        profile = make_profile(take_home=3000, expenses=4000)
        result = engine.evaluate(profile, "Budget Stabilization")
        assert result["rules_fired"].count("BS-001") == 1

    def test_optimization_self_loop(self, engine):
        """OP-001 loops to Optimization; guard should fire only once."""
        profile = make_profile(take_home=15000, expenses=6000, debt=0, assets=200000, ef_months=6)
        result = engine.evaluate(profile, "Budget Stabilization")
        assert result["rules_fired"].count("OP-001") == 1


# --- Error handling ---

class TestErrors:
    def test_unknown_state(self, engine):
        with pytest.raises(RuleEngineError, match="Unknown state"):
            engine.evaluate({}, "Nonexistent State")

    def test_missing_field(self, engine):
        with pytest.raises(RuleEngineError, match="Missing profile field"):
            engine.evaluate({}, "Budget Stabilization")

    def test_unsupported_operator(self):
        methodology = {"states": [{"name": "S", "rules": [{"id": "R1", "when": {"x": {"like": 1}}, "actions": []}]}]}
        engine = RuleEngine(methodology)
        with pytest.raises(RuleEngineError, match="Unsupported operator"):
            engine.evaluate({"x": 1}, "S")
