from typing import Dict, Any


def compute_derived_fields(profile: Dict[str, Any]) -> Dict[str, Any]:
    take_home = profile["monthly_take_home"]
    expenses = profile["monthly_expenses"]
    total_debt = profile["total_debt"]
    non_retirement_assets = profile["non_retirement_assets"]

    monthly_surplus = take_home - expenses
    debt_to_asset_ratio = (
        total_debt / non_retirement_assets if non_retirement_assets != 0 else float("inf")
    )
    is_in_deficit = monthly_surplus < 0

    return {
        "monthly_surplus": monthly_surplus,
        "debt_to_asset_ratio": debt_to_asset_ratio,
        "is_in_deficit": is_in_deficit,
    }
