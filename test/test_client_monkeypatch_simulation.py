# tests/sources/rest/test_rest_client.py

import pytest
import requests

from py_connect_etl.config import RetryPolicy, TomorrowApiConfig
from py_connect_etl.sources.rest.client import HttpMethod, RestClient


class FakeResponse:
    def __init__(self, text: str, status_code: int = 200):
        self.text = text
        self.status_code = status_code

    def raise_for_status(self):
        if self.status_code >= 400:
            error = requests.HTTPError(f"HTTP {self.status_code}")
            error.response = self
            raise error


def setup_fake_config(monkeypatch, retry_policy: RetryPolicy | None = None):
    def fake_base_endpoint():
        return "https://api.example.com/v4/"

    def fake_retry_policy():
        if retry_policy is not None:
            return retry_policy

        return RetryPolicy(
            max_attempts=3,
            delay_seconds=0.01,
            exponential_slowdown=True,
            slowdown_multiplier=1.5,
            max_delay_seconds=1.0,
        )

    monkeypatch.setattr(TomorrowApiConfig, "base_endpoint", fake_base_endpoint)
    monkeypatch.setattr(TomorrowApiConfig, "retry_policy", fake_retry_policy)


def setup_fake_sleep(monkeypatch):
    def fake_sleep(seconds):
        pass

    monkeypatch.setattr("time.sleep", fake_sleep)


def test_do_query_success_get(monkeypatch):
    setup_fake_config(monkeypatch)

    def fake_get(url, params, headers, timeout):
        assert url == "https://api.example.com/v4/weather/forecast"
        assert params == {
            "location": "12.2714051,109.1972058",
            "apikey": "test-key",
        }
        assert headers["Accept"] == "application/json"
        assert headers["Content-Type"] == "application/json"
        assert timeout == 60

        return FakeResponse('{"ok": true}', status_code=200)

    monkeypatch.setattr("requests.get", fake_get)

    result = RestClient.do_query(
        endpoint="weather/forecast",
        query={
            "location": "12.2714051,109.1972058",
            "apikey": "test-key",
        },
    )

    assert result == '{"ok": true}'


def test_do_query_success_post(monkeypatch):
    setup_fake_config(monkeypatch)

    def fake_post(url, params, json, headers, timeout):
        assert url == "https://api.example.com/v4/weather/forecast"
        assert params == {"apikey": "test-key"}
        assert json == '{"location": "12.2714051,109.1972058"}'
        assert headers["Accept"] == "application/json"
        assert headers["Content-Type"] == "application/json"
        assert timeout == 60

        return FakeResponse('{"ok": true}', status_code=200)

    monkeypatch.setattr("requests.post", fake_post)

    result = RestClient.do_query(
        endpoint="weather/forecast",
        query={"apikey": "test-key"},
        method=HttpMethod.POST,
        request='{"location": "12.2714051,109.1972058"}',
    )

    assert result == '{"ok": true}'


def test_do_query_401_is_not_retried(monkeypatch):
    setup_fake_config(monkeypatch)

    calls = 0

    def fake_get(url, params, headers, timeout):
        nonlocal calls
        calls += 1
        return FakeResponse("Unauthorized", status_code=401)

    monkeypatch.setattr("requests.get", fake_get)

    with pytest.raises(requests.HTTPError):
        RestClient.do_query(
            endpoint="weather/forecast",
            query={"apikey": "bad-key"},
        )

    assert calls == 1


def test_do_query_403_is_not_retried(monkeypatch):
    setup_fake_config(monkeypatch)

    calls = 0

    def fake_get(url, params, headers, timeout):
        nonlocal calls
        calls += 1
        return FakeResponse("Forbidden", status_code=403)

    monkeypatch.setattr("requests.get", fake_get)

    with pytest.raises(requests.HTTPError):
        RestClient.do_query(
            endpoint="weather/forecast",
            query={"apikey": "bad-key"},
        )

    assert calls == 1


def test_do_query_404_is_not_retried(monkeypatch):
    setup_fake_config(monkeypatch)

    calls = 0

    def fake_get(url, params, headers, timeout):
        nonlocal calls
        calls += 1
        return FakeResponse("Not found", status_code=404)

    monkeypatch.setattr("requests.get", fake_get)

    with pytest.raises(requests.HTTPError):
        RestClient.do_query(
            endpoint="bad/endpoint",
            query={"apikey": "test-key"},
        )

    assert calls == 1


def test_do_query_429_is_retried_then_success(monkeypatch):
    setup_fake_config(monkeypatch)
    setup_fake_sleep(monkeypatch)

    calls = 0

    def fake_get(url, params, headers, timeout):
        nonlocal calls
        calls += 1

        if calls == 1:
            return FakeResponse("Too many requests", status_code=429)

        return FakeResponse('{"ok": true}', status_code=200)

    monkeypatch.setattr("requests.get", fake_get)

    result = RestClient.do_query(
        endpoint="weather/forecast",
        query={"apikey": "test-key"},
    )

    assert result == '{"ok": true}'
    assert calls == 2


def test_do_query_500_is_retried_then_success(monkeypatch):
    setup_fake_config(monkeypatch)
    setup_fake_sleep(monkeypatch)

    calls = 0

    def fake_get(url, params, headers, timeout):
        nonlocal calls
        calls += 1

        if calls == 1:
            return FakeResponse("Server error", status_code=500)

        return FakeResponse('{"ok": true}', status_code=200)

    monkeypatch.setattr("requests.get", fake_get)

    result = RestClient.do_query(
        endpoint="weather/forecast",
        query={"apikey": "test-key"},
    )

    assert result == '{"ok": true}'
    assert calls == 2


def test_do_query_500_fails_after_all_attempts(monkeypatch):
    setup_fake_config(
        monkeypatch,
        RetryPolicy(
            max_attempts=3,
            delay_seconds=0.01,
            exponential_slowdown=True,
            slowdown_multiplier=1.5,
            max_delay_seconds=1.0,
        ),
    )
    setup_fake_sleep(monkeypatch)

    calls = 0

    def fake_get(url, params, headers, timeout):
        nonlocal calls
        calls += 1
        return FakeResponse("Server error", status_code=500)

    monkeypatch.setattr("requests.get", fake_get)

    with pytest.raises(requests.HTTPError):
        RestClient.do_query(
            endpoint="weather/forecast",
            query={"apikey": "test-key"},
        )

    assert calls == 3


def test_do_query_timeout_is_retried_then_success(monkeypatch):
    setup_fake_config(monkeypatch)
    setup_fake_sleep(monkeypatch)

    calls = 0

    def fake_get(url, params, headers, timeout):
        nonlocal calls
        calls += 1

        if calls == 1:
            raise requests.Timeout("Request timed out")

        return FakeResponse('{"ok": true}', status_code=200)

    monkeypatch.setattr("requests.get", fake_get)

    result = RestClient.do_query(
        endpoint="weather/forecast",
        query={"apikey": "test-key"},
    )

    assert result == '{"ok": true}'
    assert calls == 2


def test_do_query_timeout_fails_after_all_attempts(monkeypatch):
    setup_fake_config(
        monkeypatch,
        RetryPolicy(
            max_attempts=3,
            delay_seconds=0.01,
            exponential_slowdown=True,
            slowdown_multiplier=1.5,
            max_delay_seconds=1.0,
        ),
    )
    setup_fake_sleep(monkeypatch)

    calls = 0

    def fake_get(url, params, headers, timeout):
        nonlocal calls
        calls += 1
        raise requests.Timeout("Request timed out")

    monkeypatch.setattr("requests.get", fake_get)

    with pytest.raises(requests.Timeout):
        RestClient.do_query(
            endpoint="weather/forecast",
            query={"apikey": "test-key"},
        )

    assert calls == 3


def test_do_query_connection_error_is_retried_then_success(monkeypatch):
    setup_fake_config(monkeypatch)
    setup_fake_sleep(monkeypatch)

    calls = 0

    def fake_get(url, params, headers, timeout):
        nonlocal calls
        calls += 1

        if calls == 1:
            raise requests.ConnectionError("Connection failed")

        return FakeResponse('{"ok": true}', status_code=200)

    monkeypatch.setattr("requests.get", fake_get)

    result = RestClient.do_query(
        endpoint="weather/forecast",
        query={"apikey": "test-key"},
    )

    assert result == '{"ok": true}'
    assert calls == 2


def test_do_query_unsupported_http_method_raises_value_error(monkeypatch):
    setup_fake_config(monkeypatch)

    with pytest.raises(ValueError):
        RestClient.do_query(
            endpoint="weather/forecast",
            query={"apikey": "test-key"},
            method="DELETE",
        )