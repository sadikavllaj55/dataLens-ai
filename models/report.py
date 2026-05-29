from dataclasses import dataclass, field
from typing import Any, Dict, List

from models.issue import Decision, Issue


@dataclass
class DataQualityReport:
    dataset_summary: Dict[str, Any]
    issues: List[Issue]
    severity_breakdown: Dict[str, int]
    score: int
    decision: Decision
    recommended_actions: List[str]
    export_path: str = ""
    metadata: Dict[str, Any] = field(default_factory=dict)

    def as_dict(self) -> Dict[str, Any]:
        return {
            "dataset_summary": self.dataset_summary,
            "total_issues": len(self.issues),
            "severity_breakdown": self.severity_breakdown,
            "score": self.score,
            "decision": self.decision.value,
            "recommended_actions": self.recommended_actions,
            "issues": [issue.as_dict() for issue in self.issues],
            "metadata": self.metadata,
        }
