from pathlib import Path
from typing import Any, Dict, Iterable, Set

import yaml


class MethodologyValidationError(Exception):
    pass


ALLOWED_OPERATORS = {"eq", "neq", "lt", "lte", "gt", "gte"}
SUPPORTED_VERSIONS = {"1.0"}


def load_methodology(path: Path) -> Dict[str, Any]:
    with open(path) as f:
        methodology = yaml.safe_load(f)

    validate_methodology(methodology)
    return methodology


def validate_methodology(methodology: Dict[str, Any]) -> None:
    if not isinstance(methodology, dict):
        raise MethodologyValidationError("Methodology must be a mapping")

    version = methodology.get("version")
    if version not in SUPPORTED_VERSIONS:
        raise MethodologyValidationError(
            f"Unsupported methodology version: {version}. Supported versions: {sorted(SUPPORTED_VERSIONS)}"
        )

    states = methodology.get("states")
    if not isinstance(states, list) or not states:
        raise MethodologyValidationError("Methodology must define a non-empty 'states' list")

    start_state = methodology.get("start_state")
    if not isinstance(start_state, str) or not start_state.strip():
        raise MethodologyValidationError("Methodology must define a non-empty 'start_state'")

    state_names: Set[str] = set()
    rule_ids: Set[str] = set()

    for state in states:
        _validate_state(state, state_names, rule_ids)

    if start_state not in state_names:
        raise MethodologyValidationError(
            f"start_state '{start_state}' does not exist in states"
        )

    for state in states:
        for rule in state["rules"]:
            next_state = rule.get("next_state")
            if next_state not in state_names:
                raise MethodologyValidationError(
                    f"Rule '{rule['id']}' points to unknown next_state '{next_state}'"
                )


def _validate_state(state: Any, state_names: Set[str], rule_ids: Set[str]) -> None:
    if not isinstance(state, dict):
        raise MethodologyValidationError("Each state must be a mapping")

    name = state.get("name")
    if not isinstance(name, str) or not name.strip():
        raise MethodologyValidationError("Each state must have a non-empty 'name'")

    if name in state_names:
        raise MethodologyValidationError(f"Duplicate state name: {name}")
    state_names.add(name)

    rules = state.get("rules")
    if not isinstance(rules, list) or not rules:
        raise MethodologyValidationError(f"State '{name}' must have a non-empty 'rules' list")

    for rule in rules:
        _validate_rule(name, rule, rule_ids)


def _validate_rule(state_name: str, rule: Any, rule_ids: Set[str]) -> None:
    if not isinstance(rule, dict):
        raise MethodologyValidationError(f"State '{state_name}' has a non-mapping rule")

    rule_id = rule.get("id")
    if not isinstance(rule_id, str) or not rule_id.strip():
        raise MethodologyValidationError(f"State '{state_name}' has a rule with invalid 'id'")

    if rule_id in rule_ids:
        raise MethodologyValidationError(f"Duplicate rule id: {rule_id}")
    rule_ids.add(rule_id)

    actions = rule.get("actions")
    if not isinstance(actions, list) or not actions or not _all_non_empty_strings(actions):
        raise MethodologyValidationError(
            f"Rule '{rule_id}' must have a non-empty 'actions' list of strings"
        )

    next_state = rule.get("next_state")
    if not isinstance(next_state, str) or not next_state.strip():
        raise MethodologyValidationError(f"Rule '{rule_id}' must define a non-empty 'next_state'")

    when = rule.get("when")
    if not isinstance(when, dict) or not when:
        raise MethodologyValidationError(f"Rule '{rule_id}' must define non-empty 'when' conditions")

    for field, comparisons in when.items():
        if not isinstance(field, str) or not field.strip():
            raise MethodologyValidationError(
                f"Rule '{rule_id}' contains an invalid condition field name"
            )
        if not isinstance(comparisons, dict) or not comparisons:
            raise MethodologyValidationError(
                f"Rule '{rule_id}' field '{field}' must map to non-empty operator comparisons"
            )
        for operator in comparisons:
            if operator not in ALLOWED_OPERATORS:
                raise MethodologyValidationError(
                    f"Rule '{rule_id}' uses unsupported operator '{operator}'"
                )


def _all_non_empty_strings(values: Iterable[Any]) -> bool:
    for value in values:
        if not isinstance(value, str) or not value.strip():
            return False
    return True
