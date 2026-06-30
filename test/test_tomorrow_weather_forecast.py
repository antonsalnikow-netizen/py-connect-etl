from py_connect_etl.destinations.memory import MemoryDestination
from py_connect_etl.pipeline import Pipeline
from py_connect_etl.sources.tomorrow.weather_forecast import TomorrowWeatherForecastSource
from py_connect_etl.transforms.identity import IdentityTransform


def test_tomorrow_weather_forecast_pipeline_runs():
    source = TomorrowWeatherForecastSource(
        locations=[
            "12.2714051,109.1972058",
        ],
        timesteps=["1h", "1d"],
    )

    transform = IdentityTransform()
    destination = MemoryDestination()

    pipeline = Pipeline(
        source=source,
        transform=transform,
        destination=destination,
    )

    pipeline.run()

    assert len(destination.rows) > 0