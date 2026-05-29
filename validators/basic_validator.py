import re
from typing import Any, Dict, List

from models.dataset import Dataset


EMAIL_PATTERN = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


def validate_dataset(dataset: Dataset) -> List[Dict[str, Any]]:
    errors: List[Dict[str, Any]] = []
    required_columns = ["name", "email", "age"]

    for row_index, record in enumerate(dataset.records):
        for column in required_columns:
            if record.get(column) in (None, ""):
                errors.append(
                    {
                        "issue_type": "missing_value",
                        "column": column,
                        "row_index": row_index,
                        "description": f"{column} is missing or empty.",
                    }
                )

        email = record.get("email")
        if email and not EMAIL_PATTERN.match(str(email)):
            errors.append(
                {
                    "issue_type": "invalid_format",
                    "column": "email",
                    "row_index": row_index,
                    "description": "Email value is not in a valid format.",
                }
            )

        age = record.get("age")
        if age is not None:
            if isinstance(age, str) and age.isdigit():
                age = int(age)
                record["age"] = age
            if not isinstance(age, int):
                errors.append(
                    {
                        "issue_type": "invalid_format",
                        "column": "age",
                        "row_index": row_index,
                        "description": "Age value must be an integer.",
                    }
                )
            elif age < 0:
                errors.append(
                    {
                        "issue_type": "inconsistent",
                        "column": "age",
                        "row_index": row_index,
                        "description": "Age cannot be negative.",
                    }
                )
            elif age > 120:
                errors.append(
                    {
                        "issue_type": "inconsistent",
                        "column": "age",
                        "row_index": row_index,
                        "description": "Age is unusually high and may be inconsistent.",
                    }
                )

    return errors
