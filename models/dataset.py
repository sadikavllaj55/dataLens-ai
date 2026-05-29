from dataclasses import dataclass
from typing import Any, Dict, List


@dataclass
class Dataset:
    source_path: str
    format: str
    records: List[Dict[str, Any]]
    columns: List[str]

    @property
    def row_count(self) -> int:
        return len(self.records)

    def summary(self) -> Dict[str, Any]:
        return {
            "source_path": self.source_path,
            "format": self.format,
            "row_count": self.row_count,
            "columns": self.columns,
        }
