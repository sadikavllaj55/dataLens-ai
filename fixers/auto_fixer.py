from typing import List

from models.dataset import Dataset
from models.issue import Issue, IssueType


class AutoFixer:
    def apply_fixes(self, dataset: Dataset, issues: List[Issue]) -> Dataset:
        fixed_records = [record.copy() for record in dataset.records]
        duplicate_rows = {issue.row_index for issue in issues if issue.issue_type == IssueType.DUPLICATE.value}

        for issue in issues:
            if issue.row_index >= len(fixed_records):
                continue

            record = fixed_records[issue.row_index]
            if issue.issue_type == IssueType.MISSING_VALUE.value:
                self._fix_missing(record, issue.column)
            elif issue.issue_type == IssueType.INVALID_FORMAT.value:
                self._fix_invalid_format(record, issue.column)
            elif issue.issue_type == IssueType.INCONSISTENT.value:
                self._fix_inconsistency(record, issue.column)

        if duplicate_rows:
            fixed_records = [row for index, row in enumerate(fixed_records) if index not in duplicate_rows]

        return Dataset(
            source_path=dataset.source_path,
            format=dataset.format,
            records=fixed_records,
            columns=dataset.columns,
        )

    def _fix_missing(self, record: dict, column: str) -> None:
        if column == "email":
            record["email"] = "unknown@domain.local"
        elif column == "name":
            record["name"] = "Unknown"
        elif column == "age":
            record["age"] = 0

    def _fix_invalid_format(self, record: dict, column: str) -> None:
        if column == "email":
            raw_email = record.get("email", "")
            if isinstance(raw_email, str) and "@" not in raw_email:
                record["email"] = f"{raw_email}@domain.local"
        elif column == "age":
            age_value = record.get("age")
            try:
                record["age"] = int(age_value)
            except (TypeError, ValueError):
                record["age"] = 0

    def _fix_inconsistency(self, record: dict, column: str) -> None:
        if column == "age":
            age = record.get("age")
            if isinstance(age, int) and age < 0:
                record["age"] = 0
        if column == "email":
            if record.get("email") and record["email"].endswith(".local"):
                record["email"] = record["email"].replace(".local", ".com")
