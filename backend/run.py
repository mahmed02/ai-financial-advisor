#!/usr/bin/env python3
"""Run the financial planning engine against a profile."""

import json
import sys
from pathlib import Path

from .planner_service import PlannerService

REPO_ROOT = Path(__file__).resolve().parents[1]

def main():
    profile_path = (
        Path(sys.argv[1]) if len(sys.argv) > 1 else REPO_ROOT / "data" / "sample_profile.json"
    )
    methodology_path = REPO_ROOT / "data" / "methodology.yaml"

    with open(profile_path) as f:
        profile = json.load(f)

    planner = PlannerService(methodology_path)
    result = planner.evaluate_profile(profile=profile)

    print(f"Profile: {profile_path}")
    print(f"Final State: {result['final_state']}")
    print(f"\nRules Fired:")
    for rule in result["rules_fired"]:
        print(f"  - {rule}")
    print(f"\nRecommended Actions:")
    for action in result["actions"]:
        print(f"  - {action}")

if __name__ == "__main__":
    main()
