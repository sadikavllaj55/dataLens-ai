import csv
import json
from pathlib import Path
from typing import Any, Dict, List

from models.dataset import Dataset


class DataLoader:
    def load(self, file_path: str) -> Dataset:
        path = Path(file_path)
        if not path.exists():
            raise FileNotFoundError(f"Input file not found: {file_path}")

        file_format = path.suffix.lower().lstrip(".")
        if file_format == "json":
            return self._load_json(path)
        if file_format == "csv":
            return self._load_csv(path)

        raise ValueError(f"Unsupported data format: {file_format}")

    def _load_json(self, path: Path) -> Dataset:
        with path.open("r", encoding="utf-8") as handle:
            payload = json.load(handle)

        if isinstance(payload, dict):
            records = [payload]
        elif isinstance(payload, list):
            records = payload
        else:
            raise ValueError("JSON payload must be an object or an array of objects")

        return self._build_dataset(path.as_posix(), "json", records)

    def _load_csv(self, path: Path) -> Dataset:
        with path.open("r", encoding="utf-8", newline="") as handle:
            reader = csv.DictReader(handle)
            records = [dict(row) for row in reader]

        return self._build_dataset(path.as_posix(), "csv", records)

    def _build_dataset(self, source_path: str, file_format: str, records: List[Dict[str, Any]]) -> Dataset:
        columns = []
        if records:
            columns = list({key for record in records for key in record.keys()})

        return Dataset(source_path=source_path, format=file_format, records=records, columns=columns)
