from pathlib import Path
from typing import Any, Dict

from .derived_fields import compute_derived_fields
from .engine import RuleEngine
from .methodology_loader import load_methodology


class PlannerService:
    def __init__(self, methodology_path: Path):
        methodology = load_methodology(methodology_path)
        self._engine = RuleEngine(methodology)
        self._start_state = methodology["start_state"]

    def evaluate_profile(self, profile: Dict[str, Any]) -> Dict[str, Any]:
        full_profile = {**profile, **compute_derived_fields(profile)}
        return self._engine.evaluate(full_profile, self._start_state)
