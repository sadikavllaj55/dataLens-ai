from collections import defaultdict
from typing import Dict, List

from models.dataset import Dataset
from models.issue import Issue, IssueType, Severity


class IssueAnalyzer:
    def analyze(self, dataset: Dataset, validation_results: List[Dict[str, object]]) -> List[Issue]:
        issues: List[Issue] = []
        next_id = 1

        for validation in validation_results:
            severity = self._severity_for_issue(validation["issue_type"])
            issues.append(
                Issue(
                    id=f"ISSUE-{next_id:04d}",
                    issue_type=str(validation["issue_type"]),
                    severity=severity,
                    description=str(validation["description"]),
                    column=str(validation.get("column", "unknown")),
                    row_index=int(validation.get("row_index", 0)),
                    category=str(validation["issue_type"]),
                    details={
                        "source": "validation",
                        **{
                            key: value
                            for key, value in validation.items()
                            if key not in {"issue_type", "description", "column", "row_index"}
                        },
                    },
                )
            )
            next_id += 1

        issues.extend(self._detect_duplicates(dataset, next_id))
        issues.extend(self._detect_inconsistencies(dataset, next_id + len(issues)))

        return issues

    def _severity_for_issue(self, issue_type: str) -> Severity:
        if issue_type == IssueType.MISSING_VALUE.value:
            return Severity.MEDIUM
        if issue_type == IssueType.INVALID_FORMAT.value:
            return Severity.HIGH
        if issue_type == IssueType.DUPLICATE.value:
            return Severity.MEDIUM
        if issue_type == IssueType.INCONSISTENT.value:
            return Severity.HIGH
        return Severity.LOW

    def _detect_duplicates(self, dataset: Dataset, start_id: int) -> List[Issue]:
        seen = {}
        duplicates: List[Issue] = []
        next_id = start_id

        for row_index, record in enumerate(dataset.records):
            key = (record.get("email"), record.get("name"))
            if key in seen and key != (None, None):
                duplicates.append(
                    Issue(
                        id=f"ISSUE-{next_id:04d}",
                        issue_type=IssueType.DUPLICATE.value,
                        severity=Severity.MEDIUM,
                        description="Record appears to be a duplicate based on key fields.",
                        column="email",
                        row_index=row_index,
                        category=IssueType.DUPLICATE.value,
                        details={"duplicate_of_row": seen[key]},
                    )
                )
                next_id += 1
            else:
                seen[key] = row_index

        return duplicates

    def _detect_inconsistencies(self, dataset: Dataset, start_id: int) -> List[Issue]:
        inconsistencies: List[Issue] = []
        next_id = start_id

        for row_index, record in enumerate(dataset.records):
            age = record.get("age")
            email = record.get("email")
            if isinstance(age, int) and age > 100:
                inconsistencies.append(
                    Issue(
                        id=f"ISSUE-{next_id:04d}",
                        issue_type=IssueType.INCONSISTENT.value,
                        severity=Severity.LOW,
                        description="Age is unusually high and should be verified.",
                        column="age",
                        row_index=row_index,
                        category=IssueType.INCONSISTENT.value,
                    )
                )
                next_id += 1

            if email and "@" in email and email.endswith(".local"):
                inconsistencies.append(
                    Issue(
                        id=f"ISSUE-{next_id:04d}",
                        issue_type=IssueType.INCONSISTENT.value,
                        severity=Severity.LOW,
                        description="Email address uses a non-production domain.",
                        column="email",
                        row_index=row_index,
                        category=IssueType.INCONSISTENT.value,
                    )
                )
                next_id += 1

        return inconsistencies
