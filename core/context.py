from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional

from models.dataset import Dataset
from models.issue import Issue, Decision
from models.report import DataQualityReport


@dataclass
class PipelineContext:
    file_path: str
    mode: str = "manual"
    dataset: Optional[Dataset] = None
    validation_results: List[Dict[str, Any]] = field(default_factory=list)
    issues: List[Issue] = field(default_factory=list)
    score: int = 0
    decision: Optional[Decision] = None
    report: Optional[DataQualityReport] = None
    metadata: Dict[str, Any] = field(default_factory=dict)
