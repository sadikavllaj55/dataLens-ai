import logging
from pathlib import Path
from typing import Any, Dict
from validators.basic_validator import validate


class DataPipeline:

    def __init__(self, config: Dict[str, Any] | None = None) -> None:
        self.config = config or {}
        self.logger = logging.getLogger(self.__class__.__name__)
        self.steps = [
            self.load_data,
            self.validate_data,
            self.detect_issues,
            self.explain_issues,
            self.fix_issues,
            self.output_results,
        ]

    def run(self, file_path: str, mode: str = "manual") -> Dict[str, Any]:
        self.logger.info("Starting pipeline for %s", file_path)
        context = {
            "file_path": file_path,
            "mode": mode,
            "data": None,
            "schema": None,
            "validation": {},
            "issues": [],
            "explanations": [],
            "fixed_data": None,
            "summary": {},
        }

        for step in self.steps:
            context = step(context)

        self.logger.info("Pipeline finished")
        return context

    def load_data(self, context: Dict[str, Any]) -> Dict[str, Any]:
        file_path = context["file_path"]
        self.logger.info("Loading data file: %s", file_path)
        path = Path(file_path)
        if not path.exists():
            raise FileNotFoundError(f"Input file not found: {file_path}")

        context["data"] = {
            "source_path": file_path,
            "content": None,
            "format": path.suffix.lower().lstrip("."),
        }
        self.logger.debug("Loaded file metadata: %s", context["data"])
        return context

    def validate_data(self, context: Dict[str, Any]) -> Dict[str, Any]:
        self.logger.info("Validating data")
        context["validation"] = {"status": "pending", "errors": []}
        return context

    def detect_issues(self, context: Dict[str, Any]) -> Dict[str, Any]:
        self.logger.info("Detecting issues")
        context["issues"] = []
        return context

    def explain_issues(self, context: Dict[str, Any]) -> Dict[str, Any]:
        self.logger.info("Explaining detected issues")
        context["explanations"] = []
        return context

    def fix_issues(self, context: Dict[str, Any]) -> Dict[str, Any]:
        self.logger.info("Applying fixes")
        context["fixed_data"] = context.get("data")
        return context

    def output_results(self, context: Dict[str, Any]) -> Dict[str, Any]:
        self.logger.info("Preparing output summary")
        context["summary"] = {
            "file": context["file_path"],
            "mode": context["mode"],
            "issues_found": len(context.get("issues", [])),
        }
        return context

    def validate_data(self, context: Dict[str, Any]) -> Dict[str, Any]:
        data = context["data"]

        errors = validate(data)

        context["errors"] = errors

        return context