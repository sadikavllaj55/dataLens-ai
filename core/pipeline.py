import logging
from typing import Optional

from core.context import PipelineContext
from reports.report_generator import ReportGenerator
from services.data_quality_service import DataQualityService


class DataPipeline:

    def __init__(
        self,
        service: Optional[DataQualityService] = None,
        reporter: Optional[ReportGenerator] = None,
    ) -> None:
        self.logger = logging.getLogger(self.__class__.__name__)
        self.service = service or DataQualityService()
        self.reporter = reporter or ReportGenerator()
        self.steps = [
            self.load_dataset,
            self.validate_dataset,
            self.detect_issues,
            self.apply_scoring,
            self.build_report,
        ]

    def run(self, file_path: str, mode: str = "manual") -> PipelineContext:
        self.logger.info("Starting pipeline for %s", file_path)
        context = PipelineContext(file_path=file_path, mode=mode)

        for step in self.steps:
            context = step(context)

        if context.report and context.report.export_path:
            self.reporter.export_json(context.report, context.report.export_path)

        self.logger.info(
            "Pipeline finished with decision=%s score=%s",
            context.report.decision.value if context.report else "UNKNOWN",
            context.score,
        )
        return context

    def load_dataset(self, context: PipelineContext) -> PipelineContext:
        context.dataset = self.service.loader.load(context.file_path)
        return context

    def validate_dataset(self, context: PipelineContext) -> PipelineContext:
        context.validation_results = self.service.validate(context.dataset)
        return context

    def detect_issues(self, context: PipelineContext) -> PipelineContext:
        context.issues = self.service.analyze(context.dataset, context.validation_results)
        if context.mode == "auto":
            context.dataset = self.service.fixer.apply_fixes(context.dataset, context.issues)
        return context

    def apply_scoring(self, context: PipelineContext) -> PipelineContext:
        context.score = self.service.calculate_score(context.issues)
        context.decision = self.service.decide(context.score, context.issues)
        return context

    def build_report(self, context: PipelineContext) -> PipelineContext:
        actions = self.service.recommend_actions(context.decision, context.issues)
        context.report = self.service.build_report(
            context.dataset,
            context.issues,
            context.score,
            context.decision,
            actions,
        )
        return context
