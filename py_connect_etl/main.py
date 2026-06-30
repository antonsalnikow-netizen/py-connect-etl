# main.py

import argparse

from py_connect_etl.destinations.csv import CsvDestination
from py_connect_etl.destinations.file import FileDestinationFormat
from py_connect_etl.destinations.jsonl import JsonlDestination
from py_connect_etl.logging_config import configure_logging
from py_connect_etl.pipeline import Pipeline
from py_connect_etl.sources.tomorrow.weather_forecast import TomorrowWeatherForecastSource
from py_connect_etl.transforms.identity import IdentityTransform


def create_source(args):
    if args.source == "tomorrow-forecast":
        return TomorrowWeatherForecastSource(
            locations=args.location,
            timesteps=args.timesteps,
        )

    raise ValueError(f"Unsupported source: {args.source}")


def create_transform(args):
    if args.transform == "identity":
        return IdentityTransform()

    raise ValueError(f"Unsupported transform: {args.transform}")


def create_destination(args):
    if args.destination == FileDestinationFormat.JSONL:
        return JsonlDestination(
            file_path=args.output,
        )
    elif args.destination == FileDestinationFormat.CSV:
        return CsvDestination(
            file_path=args.output,
        )

    raise ValueError(f"Unsupported destination: {args.destination}")


def parse_args():
    parser = argparse.ArgumentParser()

    parser.add_argument("--source", required=True)
    parser.add_argument("--transform", default="identity")
    parser.add_argument("--destination", required=True)

    parser.add_argument("--location", action="append", required=True)
    parser.add_argument("--timesteps", nargs="+", default=["1d"])
    parser.add_argument("--output", required=True)

    return parser.parse_args()


def main() -> None:
    configure_logging()

    args = parse_args()

    source = create_source(args)
    transform = create_transform(args)
    destination = create_destination(args)

    pipeline = Pipeline(
        source=source,
        transform=transform,
        destination=destination,
    )

    pipeline.run()


if __name__ == "__main__":
    main()