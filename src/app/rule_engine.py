from __future__ import annotations

from datetime import datetime
from pathlib import Path
import re
from typing import Any

from app.models import Issue, Report, ReportSummary, Rule


def _compare(left: Any, operator: str, right: Any) -> bool:
    if operator == "<=":
        return left <= right
    if operator == "<":
        return left < right
    if operator == ">=":
        return left >= right
    if operator == ">":
        return left > right
    if operator == "==":
        return left == right
    raise ValueError(f"Unsupported operator: {operator}")


def _get_value(payload: dict[str, Any], path: str) -> Any:
    current: Any = payload
    for segment in path.split("."):
        name = segment
        index = None
        match = re.fullmatch(r"([A-Za-z0-9_]+)\[(\d+)\]", segment)
        if match:
            name = match.group(1)
            index = int(match.group(2))

        if not isinstance(current, dict) or name not in current:
            return None

        current = current[name]
        if index is not None:
            if not isinstance(current, list) or index >= len(current):
                return None
            current = current[index]
    return current


def evaluate_rule(rule: Rule, payload: dict[str, Any]) -> Issue | None:
    value = _get_value(payload, rule.field)

    if rule.type == "required":
        if value is None or value == "":
            return Issue(
                rule_id=rule.rule_id,
                rule_name=rule.name,
                field=rule.field,
                severity=rule.severity,
                actual_value=value,
                expected_value="non-empty value",
                message=rule.message,
                suggestion=rule.suggestion,
            )
        return None

    if rule.type == "enum":
        if value not in (rule.allowed_values or []):
            return Issue(
                rule_id=rule.rule_id,
                rule_name=rule.name,
                field=rule.field,
                severity=rule.severity,
                actual_value=value,
                expected_value=rule.allowed_values,
                message=rule.message,
                suggestion=rule.suggestion,
            )
        return None

    if rule.type == "numeric_range":
        if value is None or not isinstance(value, (int, float)):
            return Issue(
                rule_id=rule.rule_id,
                rule_name=rule.name,
                field=rule.field,
                severity=rule.severity,
                actual_value=value,
                expected_value=f"{rule.min}..{rule.max}",
                message=rule.message,
                suggestion=rule.suggestion,
            )
        if rule.min is not None and value < rule.min:
            return Issue(
                rule_id=rule.rule_id,
                rule_name=rule.name,
                field=rule.field,
                severity=rule.severity,
                actual_value=value,
                expected_value=f">={rule.min}",
                message=rule.message,
                suggestion=rule.suggestion,
            )
        if rule.max is not None and value > rule.max:
            return Issue(
                rule_id=rule.rule_id,
                rule_name=rule.name,
                field=rule.field,
                severity=rule.severity,
                actual_value=value,
                expected_value=f"<={rule.max}",
                message=rule.message,
                suggestion=rule.suggestion,
            )
        return None

    if rule.type == "cross_field_compare":
        other_value = _get_value(payload, rule.compare_to_field or "")
        if value is None or other_value is None:
            return Issue(
                rule_id=rule.rule_id,
                rule_name=rule.name,
                field=rule.field,
                severity=rule.severity,
                actual_value=value,
                expected_value=f"{rule.field} {rule.operator} {rule.compare_to_field}",
                message=rule.message,
                suggestion=rule.suggestion,
            )
        if not _compare(value, rule.operator or "==", other_value):
            return Issue(
                rule_id=rule.rule_id,
                rule_name=rule.name,
                field=rule.field,
                severity=rule.severity,
                actual_value=value,
                expected_value=f"{rule.operator} {other_value}",
                message=rule.message,
                suggestion=rule.suggestion,
            )
        return None

    if rule.type == "sum_match":
        component_values = [_get_value(payload, field) for field in (rule.component_fields or [])]
        if value is None or any(component is None or not isinstance(component, (int, float)) for component in component_values):
            return Issue(
                rule_id=rule.rule_id,
                rule_name=rule.name,
                field=rule.field,
                severity=rule.severity,
                actual_value=value,
                expected_value=rule.component_fields,
                message=rule.message,
                suggestion=rule.suggestion,
            )
        expected_sum = sum(component_values)
        tolerance = rule.tolerance or 0
        if abs(float(value) - float(expected_sum)) > tolerance:
            return Issue(
                rule_id=rule.rule_id,
                rule_name=rule.name,
                field=rule.field,
                severity=rule.severity,
                actual_value=value,
                expected_value=round(expected_sum, 3),
                message=rule.message,
                suggestion=rule.suggestion,
            )
        return None

    raise ValueError(f"Unsupported rule type: {rule.type}")


def build_report(
    *,
    rules: list[Rule],
    payload: dict[str, Any],
    input_file: Path,
    dictionary_file: Path,
) -> Report:
    issues = [issue for rule in rules if (issue := evaluate_rule(rule, payload)) is not None]
    failed_rules = len(issues)
    summary = ReportSummary(
        total_rules=len(rules),
        passed_rules=len(rules) - failed_rules,
        failed_rules=failed_rules,
        status="fail" if failed_rules else "pass",
    )
    return Report(
        run_id=datetime.now().astimezone().isoformat(timespec="seconds"),
        input_file=input_file.name,
        dictionary_file=dictionary_file.name,
        summary=summary,
        issues=issues,
    )
