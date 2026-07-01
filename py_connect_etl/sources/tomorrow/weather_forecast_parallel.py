import logging
from collections.abc import Iterable
from concurrent.futures import ThreadPoolExecutor, as_completed

from py_connect_etl.sources.tomorrow.weather_forecast import TomorrowWeatherForecastSource
from py_connect_etl.sources.tomorrow.dto.weather_forecast_models import TomorrowForecastIntervalRawDto


logger = logging.getLogger(__name__)


class ParallelTomorrowWeatherForecastSource(TomorrowWeatherForecastSource):
    def __init__(
        self,
        locations: list[str],
        timesteps: list[str] | None = None,
        units: str = "metric",
        max_workers: int = 4,
        preserve_location_order: bool = False,
    ):
        super().__init__(
            locations=locations,
            timesteps=timesteps,
            units=units,
        )

        self.max_workers = max_workers
        self.preserve_location_order = preserve_location_order

    def extract(self) -> Iterable[TomorrowForecastIntervalRawDto]:
        logger.info(
            "Starting parallel Tomorrow.io forecast extraction: locations=%s max_workers=%s preserve_location_order=%s",
            len(self.locations),
            self.max_workers,
            self.preserve_location_order,
        )

        if (self.preserve_location_order):
            yield from self.extract_preserving_order()
            return

        yield from self.extract_as_completed()

    def extract_as_completed(self) -> Iterable[TomorrowForecastIntervalRawDto]:
        with ThreadPoolExecutor(max_workers=self.max_workers) as executor:
            future_to_location = {
                executor.submit(self.read_location, location): location 
                for location in self.locations
            }

            for future in as_completed(future_to_location):
                location = future_to_location[future]

                try:
                    response = future.result()
                except Exception:
                    logger.exception(
                        "Failed to read Tomorrow.io forecast for location=%s",
                        location,
                    )
                    raise

                logger.info(
                    "Finished Tomorrow.io forecast request for location=%s intervals=%s",
                    location,
                    len(response.intervals),
                )

                for interval in response.intervals:
                    yield interval

    def extract_preserving_order(self) -> Iterable[TomorrowForecastIntervalRawDto]:
        with ThreadPoolExecutor(max_workers=self.max_workers) as executor:
            responses = executor.map(
                self.read_location,
                self.locations,
            )

            for location, response in zip(self.locations, responses):
                logger.info(
                    "Finished Tomorrow.io forecast request for location=%s intervals=%s",
                    location,
                    len(response.intervals),
                )

                for interval in response.intervals:
                    yield interval