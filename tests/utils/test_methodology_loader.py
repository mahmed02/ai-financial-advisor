from pathlib import Path

import pytest

from backend.methodology_loader import MethodologyValidationError, load_methodology, validate_methodology


def test_load_valid_methodology():
    repo_root = Path(__file__).resolve().parents[2]
    methodology = load_methodology(repo_root / "data" / "methodology.yaml")
    assert methodology["version"] == "1.0"
    assert methodology["start_state"] == "Budget Stabilization"


def test_rejects_unsupported_version():
    methodology = {
        "version": "2.0",
        "start_state": "Start",
        "states": [
            {
                "name": "Start",
                "rules": [
                    {
                        "id": "R-1",
                        "when": {"x": {"eq": 1}},
                        "actions": ["Do thing"],
                        "next_state": "Start",
                    }
                ],
            }
        ],
    }

    with pytest.raises(MethodologyValidationError, match="Unsupported methodology version"):
        validate_methodology(methodology)


def test_rejects_unknown_next_state():
    methodology = {
        "version": "1.0",
        "start_state": "Start",
        "states": [
            {
                "name": "Start",
                "rules": [
                    {
                        "id": "R-1",
                        "when": {"x": {"eq": 1}},
                        "actions": ["Do thing"],
                        "next_state": "Missing",
                    }
                ],
            }
        ],
    }

    with pytest.raises(MethodologyValidationError, match="unknown next_state"):
        validate_methodology(methodology)
