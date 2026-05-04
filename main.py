import argparse
import logging
from core.workflow import DataPipeline


def configure_logging() -> None:
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s %(levelname)s %(name)s %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )


def parse_arguments() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="DataLens AI - structured data validation and AI explanation platform")
    parser.add_argument("file", help="Path to the input data file (JSON, XML, CSV)")
    parser.add_argument("--mode", choices=["manual", "auto"], default="manual", help="Fix mode for data issues")
    return parser.parse_args()


def main() -> None:
    configure_logging()
    args = parse_arguments()

    pipeline = DataPipeline()
    result = pipeline.run(args.file, mode=args.mode)

    logging.info("Pipeline completed")
    logging.info("Result summary: %s", result.get("summary", {}))


if __name__ == "__main__":
    main()

    
