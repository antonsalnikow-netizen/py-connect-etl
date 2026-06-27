import json

from py_connect_etl.config import TomorrowApiConfig
from py_connect_etl.sources.rest.client import RestClient


def test_tomorrow_forecast_real_api():
    api_key = TomorrowApiConfig.api_key()
    location = "12.2714051,109.1972058"

    response_text = RestClient.do_query(
        endpoint="weather/forecast",
        query={
            "location": location,
            "apikey": api_key,
        },
    )

    assert response_text is not None
    assert isinstance(response_text, str)
    assert response_text != ""

    response_json = json.loads(response_text)

    assert isinstance(response_json, dict)