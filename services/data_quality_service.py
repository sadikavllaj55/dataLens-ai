from typing import Dict, List, Optional

from analyzers.issue_analyzer import IssueAnalyzer
from fixers.auto_fixer import AutoFixer
from models.dataset import Dataset
from models.issue import Decision, Issue, IssueType, Severity
from models.report import DataQualityReport
from services.data_loader import DataLoader
from validators.basic_validator import validate_dataset


DEFAULT_WEIGHTS: Dict[str, int] = {
    IssueType.MISSING_VALUE.value: 10,
    IssueType.INVALID_FORMAT.value: 15,
    IssueType.DUPLICATE.value: 12,
    IssueType.INCONSISTENT.value: 20,
}

SEVERITY_MULTIPLIER: Dict[Severity, float] = {
    Severity.LOW: 0.8,
    Severity.MEDIUM: 1.0,
    Severity.HIGH: 1.5,
    Severity.CRITICAL: 2.5,
}


class DataQualityService:
    def __init__(
        self,
        loader: Optional[DataLoader] = None,
        analyzer: Optional[IssueAnalyzer] = None,
        fixer: Optional[AutoFixer] = None,
        weights: Optional[Dict[str, int]] = None,
    ) -> None:
        self.loader = loader or DataLoader()
        self.analyzer = analyzer or IssueAnalyzer()
        self.fixer = fixer or AutoFixer()
        self.weights = weights or DEFAULT_WEIGHTS

    def validate(self, dataset: Dataset) -> List[Dict[str, object]]:
        return validate_dataset(dataset)

    def analyze(self, dataset: Dataset, validation_results: List[Dict[str, object]]) -> List[Issue]:
        return self.analyzer.analyze(dataset, validation_results)

    def calculate_score(self, issues: List[Issue]) -> int:
        raw_score = 100
        for issue in issues:
            issue_weight = self.weights.get(issue.issue_type, 8)
            severity_multiplier = SEVERITY_MULTIPLIER.get(issue.severity, 1.0)
            deduction = int(issue_weight * severity_multiplier)
            raw_score -= deduction

        score = max(0, min(100, raw_score))
        return score

    def decide(self, score: int, issues: List[Issue]) -> Decision:
        has_critical = any(issue.severity == Severity.CRITICAL for issue in issues)
        if has_critical or score < 70:
            return Decision.REJECTED
        if score < 90:
            return Decision.NEEDS_REVIEW
        return Decision.ACCEPTED

    def recommend_actions(self, decision: Decision, issues: List[Issue]) -> List[str]:
        actions: List[str] = []
        if decision == Decision.REJECTED:
            actions.append("Review critical issues and stop pipeline until data is corrected.")
        if decision == Decision.NEEDS_REVIEW:
            actions.append("Resolve medium and high severity issues before accepting the dataset.")
        if decision == Decision.ACCEPTED:
            actions.append("Monitor future ingests and enforce data quality thresholds.")

        categories = {issue.category for issue in issues}
        if IssueType.DUPLICATE.value in categories:
            actions.append("Remove duplicate records or enforce unique constraints.")
        if IssueType.MISSING_VALUE.value in categories:
            actions.append("Populate missing values with defaults or request complete data.")
        if IssueType.INVALID_FORMAT.value in categories:
            actions.append("Apply formatting rules to standardize invalid fields.")
        if IssueType.INCONSISTENT.value in categories:
            actions.append("Validate data consistency rules and cross-field relationships.")

        return actions

    def build_report(
        self,
        dataset: Dataset,
        issues: List[Issue],
        score: int,
        decision: Decision,
        recommended_actions: List[str],
    ) -> DataQualityReport:
        severity_breakdown = {severity.value: 0 for severity in Severity}
        for issue in issues:
            severity_breakdown[issue.severity.value] += 1

        return DataQualityReport(
            dataset_summary=dataset.summary(),
            issues=issues,
            severity_breakdown=severity_breakdown,
            score=score,
            decision=decision,
            recommended_actions=recommended_actions,
        )
