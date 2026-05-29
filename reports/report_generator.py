import csv
import json
from pathlib import Path
from typing import Dict

from models.report import DataQualityReport


class ReportGenerator:
    def to_json(self, report: DataQualityReport) -> str:
        return json.dumps(report.as_dict(), indent=2)

    def export_json(self, report: DataQualityReport, destination: str) -> None:
        path = Path(destination)
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("w", encoding="utf-8") as handle:
            handle.write(self.to_json(report))

    def export_csv(self, report: DataQualityReport, destination: str) -> None:
        path = Path(destination)
        path.parent.mkdir(parents=True, exist_ok=True)

        with path.open("w", encoding="utf-8", newline="") as csvfile:
            writer = csv.writer(csvfile)
            writer.writerow(["field", "value"])
            writer.writerow(["source_path", report.dataset_summary.get("source_path")])
            writer.writerow(["format", report.dataset_summary.get("format")])
            writer.writerow(["row_count", report.dataset_summary.get("row_count")])
            writer.writerow(["score", report.score])
            writer.writerow(["decision", report.decision.value])
            writer.writerow([])
            writer.writerow(["severity", "count"])
            for severity, count in report.severity_breakdown.items():
                writer.writerow([severity, count])
