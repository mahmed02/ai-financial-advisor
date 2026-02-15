#!/usr/bin/env python3
"""Run the financial planning engine against a profile."""

import json
import sys
import yaml
from pathlib import Path

from engine import RuleEngine
from derived_fields import compute_derived_fields

def main():
    profile_path = sys.argv[1] if len(sys.argv) > 1 else str(Path(__file__).parent / "sample_profile.json")
    methodology_path = Path(__file__).parent / "methodology.yaml"

    with open(profile_path) as f:
        profile = json.load(f)

    with open(methodology_path) as f:
        methodology = yaml.safe_load(f)

    profile.update(compute_derived_fields(profile))

    engine = RuleEngine(methodology)
    result = engine.evaluate(profile=profile, start_state="Budget Stabilization")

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
