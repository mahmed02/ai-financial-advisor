from copy import deepcopy
from typing import Dict, List, Any, Set, Tuple


class RuleEngineError(Exception):
    pass


class RuleEngine:
    def __init__(self, methodology: Dict[str, Any]):
        self.states = {
            state["name"]: state
            for state in methodology.get("states", [])
        }

    def evaluate(self, profile: Dict[str, Any], start_state: str) -> Dict[str, Any]:
        current_state = start_state
        all_actions: List[str] = []
        rules_fired: List[str] = []
        fired_pairs: Set[Tuple[str, str]] = set()
        state_path: List[str] = [start_state]
        trace: List[Dict[str, Any]] = []

        while True:
            state = self.states.get(current_state)
            if not state:
                raise RuleEngineError(f"Unknown state: {current_state}")

            rule = self._find_matching_rule(state["rules"], profile)

            if not rule:
                break

            pair = (current_state, rule["id"])
            if pair in fired_pairs:
                break  # loop guard
            fired_pairs.add(pair)

            rules_fired.append(rule["id"])
            all_actions.extend(rule.get("actions", []))

            next_state = rule.get("next_state")
            trace.append(
                {
                    "state": current_state,
                    "rule_id": rule["id"],
                    "matched_conditions": deepcopy(rule.get("when", {})),
                    "next_state": next_state,
                }
            )
            if not next_state:
                break

            current_state = next_state
            state_path.append(current_state)

        return {
            "final_state": current_state,
            "actions": all_actions,
            "rules_fired": rules_fired,
            "state_path": state_path,
            "trace": trace,
        }

    def _find_matching_rule(self, rules: List[Dict[str, Any]], profile: Dict[str, Any]):
        for rule in rules:
            if self._rule_matches(rule.get("when", {}), profile):
                return rule
        return None

    def _rule_matches(self, conditions: Dict[str, Any], profile: Dict[str, Any]) -> bool:
        for field, comparison in conditions.items():
            if field not in profile:
                raise RuleEngineError(f"Missing profile field: {field}")

            value = profile[field]

            for operator, expected in comparison.items():
                expected_value = (
                    profile.get(expected) if isinstance(expected, str) else expected
                )

                if not self._compare(value, operator, expected_value):
                    return False

        return True

    @staticmethod
    def _compare(actual, operator, expected) -> bool:
        if operator == "eq":
            return actual == expected
        if operator == "neq":
            return actual != expected
        if operator == "lt":
            return actual < expected
        if operator == "lte":
            return actual <= expected
        if operator == "gt":
            return actual > expected
        if operator == "gte":
            return actual >= expected

        raise RuleEngineError(f"Unsupported operator: {operator}")
