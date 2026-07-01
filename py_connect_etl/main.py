import argparse
import json
import logging
import sys
from pathlib import Path
from typing import Any

from py_connect_etl.destinations.csv import CsvDestination
from py_connect_etl.destinations.jsonl import JsonlDestination
from py_connect_etl.logging_config import configure_logging
from py_connect_etl.pipeline import Pipeline
from py_connect_etl.sources.tomorrow.weather_forecast_parallel import ParallelTomorrowWeatherForecastSource
from py_connect_etl.sources.tomorrow.weather_forecast import TomorrowWeatherForecastSource
from py_connect_etl.transforms.identity import IdentityTransform


logger = logging.getLogger(__name__)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser()
    parser.add_argument("--config", required = False)
    return parser.parse_args()


def load_config(args: argparse.Namespace) -> dict[str, Any]:
    if (args.config is not None):
        with Path(args.config).open("r", encoding = "utf-8") as file:
            return json.load(file)

    if (not sys.stdin.isatty()):
        return json.load(sys.stdin)

    raise ValueError("Config is required. Use --config file.json or pipe JSON to stdin.")


def log_config(config: dict[str, Any]) -> None:
    logger.info(
        "Starting pipeline with configuration:\n%s",
        json.dumps(
            config,
            indent = 2,
            ensure_ascii = False,
        ),
    )


def create_source(config: dict[str, Any]):
    source_name = config["source"]

    if (source_name == "tomorrow-weather-forecast"):
        return TomorrowWeatherForecastSource(
            locations = config["locations"],
            timesteps = config.get("timesteps", ["1d"]),
            units = config.get("units", "metric"),
        )

    if (source_name == "parallel-tomorrow-weather-forecast"):
        return ParallelTomorrowWeatherForecastSource(
            locations = config["locations"],
            timesteps = config.get("timesteps", ["1d"]),
            units = config.get("units", "metric"),
            max_workers = config.get("max_workers", 4),
            preserve_location_order = config.get("preserve_location_order", False),
        )

    raise ValueError(f"Unsupported source: {source_name!r}")


def create_transform(config: dict[str, Any]):
    transform_name = config.get("transform", "identity")

    if (transform_name == "identity"):
        return IdentityTransform()

    raise ValueError(f"Unsupported transform: {transform_name!r}")


def create_destination(config: dict[str, Any]):
    destination_name = config["destination"]

    if (destination_name == "jsonl"):
        return JsonlDestination(
            file_path = config["output"],
        )

    if (destination_name == "csv"):
        return CsvDestination(
            file_path = config["output"],
        )

    raise ValueError(f"Unsupported destination: {destination_name!r}")


def main() -> None:
    configure_logging()

    logger.info("Application started")

    args = parse_args()
    config = load_config(args)

    log_config(config)

    source = create_source(config)
    transform = create_transform(config)
    destination = create_destination(config)

    pipeline = Pipeline(
        source = source,
        transform = transform,
        destination = destination,
    )

    pipeline.run()

    logger.info("Application finished successfully")


if (__name__ == "__main__"):
    main()