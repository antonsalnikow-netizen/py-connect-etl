import json
from collections.abc import Iterable
from decimal import Decimal
from typing import Any

from py_connect_etl.config import TomorrowApiConfig
from py_connect_etl.mapping.dto_materializer import DtoMaterializer
from py_connect_etl.sources.rest.client import RestClient
from py_connect_etl.sources.tomorrow.dto.weather_forecast_models import (
    TomorrowForecastDailyValuesRawDto,
    TomorrowForecastHourlyValuesRawDto,
    TomorrowForecastIntervalRawDto,
    TomorrowForecastMinutelyValuesRawDto,
    TomorrowForecastResponseRawDto,
    TomorrowForecastTimestep,
    TomorrowForecastValuesRawDto,
)


class TomorrowWeatherForecastSource:
    def __init__(
        self,
        locations: list[str],
        timesteps: list[str] | None = None,
        units: str = "metric",
    ):
        self.locations = locations
        self.timesteps = timesteps or ["1d"]
        self.units = units

    def extract(self) -> Iterable[TomorrowForecastIntervalRawDto]:
        for location in self.locations:
            response = self.read_location(location)

            for interval in response.intervals:
                yield interval

    def read_location(
        self,
        location: str,
    ) -> TomorrowForecastResponseRawDto:
        response_text = RestClient.do_query(
            endpoint="weather/forecast",
            query={
                "location": location,
                "apikey": TomorrowApiConfig.api_key(),
                "timesteps": ",".join(self.timesteps),
                "units": self.units,
            },
        )

        response_json = json.loads(
            response_text,
            parse_float=Decimal,
        )

        if (not isinstance(response_json, dict)):
            raise ValueError("Forecast response root must be an object")

        return self.materialize_response(
            location=location,
            response_json=response_json,
        )

    def materialize_response(
        self,
        location: str,
        response_json: dict[str, Any],
    ) -> TomorrowForecastResponseRawDto:
        timelines = response_json.get("timelines")

        if (not isinstance(timelines, dict)):
            raise ValueError("Forecast response must contain 'timelines' object")

        intervals: list[TomorrowForecastIntervalRawDto] = []

        for timestep_name, timeline_items in timelines.items():
            timestep = self.materialize_timestep(timestep_name)

            if (not isinstance(timeline_items, list)):
                raise ValueError(f"Timeline {timestep_name!r} must be a list")

            for timeline_item in timeline_items:
                interval = self.materialize_interval(
                    location=location,
                    timestep=timestep,
                    timeline_item=timeline_item,
                )

                intervals.append(interval)

        return TomorrowForecastResponseRawDto(
            location=location,
            intervals=intervals,
        )

    def materialize_timestep(
        self,
        timestep_name: Any,
    ) -> TomorrowForecastTimestep:
        if (not isinstance(timestep_name, str)):
            raise ValueError(
                f"Timeline name must be string. Actual value: {timestep_name!r}"
            )

        try:
            return TomorrowForecastTimestep(timestep_name)
        except ValueError as e:
            raise ValueError(
                f"Unsupported Tomorrow forecast timestep: {timestep_name!r}"
            ) from e

    def materialize_interval(
        self,
        location: str,
        timestep: TomorrowForecastTimestep,
        timeline_item: Any,
    ) -> TomorrowForecastIntervalRawDto:
        if (not isinstance(timeline_item, dict)):
            raise ValueError(
                f"Forecast interval must be an object. "
                f"Actual value: {timeline_item!r}"
            )

        time_value = DtoMaterializer.to_datetime(
            timeline_item.get("time"),
            "time",
        )

        if (time_value is None):
            raise ValueError("Forecast interval must contain 'time'")

        values = timeline_item.get("values")

        if (not isinstance(values, dict)):
            raise ValueError(
                f"Forecast interval must contain object 'values'. "
                f"Actual value: {values!r}"
            )

        return TomorrowForecastIntervalRawDto(
            location=location,
            timestep=timestep,
            time=time_value,
            values=self.materialize_values(
                timestep=timestep,
                values=values,
            ),
        )

    def materialize_values(
        self,
        timestep: TomorrowForecastTimestep,
        values: dict[str, Any],
    ) -> TomorrowForecastValuesRawDto:
        if (timestep == TomorrowForecastTimestep.MINUTELY):
            return DtoMaterializer.materialize(
                TomorrowForecastMinutelyValuesRawDto,
                values,
            )

        if (timestep == TomorrowForecastTimestep.HOURLY):
            return DtoMaterializer.materialize(
                TomorrowForecastHourlyValuesRawDto,
                values,
            )

        if (timestep == TomorrowForecastTimestep.DAILY):
            return DtoMaterializer.materialize(
                TomorrowForecastDailyValuesRawDto,
                values,
            )

        raise ValueError(f"Unsupported timestep: {timestep!r}")