from dataclasses import dataclass, field
from enum import Enum
from typing import Any, Dict


class IssueType(Enum):
    MISSING_VALUE = "missing_value"
    INVALID_FORMAT = "invalid_format"
    DUPLICATE = "duplicate"
    INCONSISTENT = "inconsistent"


class Severity(Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class Decision(Enum):
    ACCEPTED = "ACCEPTED"
    NEEDS_REVIEW = "NEEDS_REVIEW"
    REJECTED = "REJECTED"


@dataclass
class Issue:
    id: str
    issue_type: str
    severity: Severity
    description: str
    column: str
    row_index: int
    category: str
    details: Dict[str, Any] = field(default_factory=dict)

    def as_dict(self) -> Dict[str, Any]:
        return {
            "id": self.id,
            "type": self.issue_type,
            "severity": self.severity.value,
            "description": self.description,
            "column": self.column,
            "row_index": self.row_index,
            "category": self.category,
            "details": self.details,
        }
