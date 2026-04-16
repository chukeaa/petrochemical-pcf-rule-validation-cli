from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any, Literal


RuleType = Literal["required", "enum", "numeric_range", "cross_field_compare", "sum_match"]
Severity = Literal["error", "warning", "info"]


@dataclass
class Rule:
    rule_id: str
    name: str
    field: str
    type: RuleType
    severity: Severity
    message: str
    suggestion: str
    allowed_values: list[str] | None = None
    min: float | None = None
    max: float | None = None
    operator: str | None = None
    compare_to_field: str | None = None
    component_fields: list[str] | None = None
    tolerance: float | None = None


@dataclass
class Issue:
    rule_id: str
    rule_name: str
    field: str
    severity: Severity
    message: str
    suggestion: str
    actual_value: Any = None
    expected_value: Any = None


@dataclass
class ReportSummary:
    total_rules: int
    passed_rules: int
    failed_rules: int
    status: Literal["pass", "fail"]


@dataclass
class Report:
    run_id: str
    input_file: str
    dictionary_file: str
    summary: ReportSummary
    issues: list[Issue] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)
