from pydantic import ValidationError

from backend.api import FinancialProfile, evaluate, health


def test_health():
    assert health() == {"status": "ok"}


def test_evaluate_success_includes_trace():
    profile = FinancialProfile(
        monthly_take_home=6000,
        monthly_expenses=4500,
        total_debt=42000,
        non_retirement_assets=8000,
        emergency_fund_months=0,
    )

    result = evaluate(profile)
    assert "final_state" in result
    assert "actions" in result
    assert "rules_fired" in result
    assert "state_path" in result
    assert "trace" in result
    assert result["state_path"][0] == "Budget Stabilization"
    assert all("matched_conditions" in item for item in result["trace"])


def test_financial_profile_rejects_negative_numbers():
    try:
        FinancialProfile(
            monthly_take_home=-1,
            monthly_expenses=4500,
            total_debt=42000,
            non_retirement_assets=8000,
            emergency_fund_months=0,
        )
        assert False, "Expected ValidationError"
    except ValidationError:
        pass
