import argparse
import logging
from pathlib import Path
from core.pipeline import DataPipeline
from reports.report_generator import ReportGenerator


def configure_logging() -> None:
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s %(levelname)s %(name)s %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )


def parse_arguments() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="DataLens AI - structured data validation backend"
    )

    subparsers = parser.add_subparsers(dest="command", required=True)

    run_parser = subparsers.add_parser("run", help="Run data pipeline")
    run_parser.add_argument("--file", required=True, help="Path to input file")
    run_parser.add_argument(
        "--mode",
        choices=["manual", "auto"],
        default="manual",
        help="Processing mode",
    )
    run_parser.add_argument(
        "--report",
        default="data_quality_report.json",
        help="Output JSON report file",
    )
    run_parser.add_argument(
        "--export-csv",
        default="",
        help="Optional CSV export file",
    )

    return parser.parse_args()


def main() -> None:
    configure_logging()
    args = parse_arguments()

    pipeline = DataPipeline()
    report_generator = ReportGenerator()

    try:
        if args.command == "run":
            context = pipeline.run(args.file, mode=args.mode)
        if context.report:
            context.report.export_path = args.report
            report_generator.export_json(context.report, args.report)
            logging.info("Data quality report written to %s", args.report)

            if args.export_csv:
                report_generator.export_csv(context.report, args.export_csv)
                logging.info("CSV report written to %s", args.export_csv)

            logging.info("Final decision=%s score=%s", context.report.decision.value, context.report.score)
        else:
            logging.warning("Pipeline completed but no report was generated.")

    except FileNotFoundError as e:
        logging.error("File error: %s", e)
    except Exception as e:
        logging.exception("Unexpected error during pipeline execution")


if __name__ == "__main__":
    main()

    
