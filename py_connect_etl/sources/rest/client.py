from enum import Enum
from typing import Any, Annotated
import requests
import time

from py_connect_etl.config import TomorrowApiConfig

class HttpMethod(str, Enum):
    GET = "GET"
    POST = "POST"

class RestClient:

    @staticmethod
    def do_query(
        endpoint:       Annotated[str, "Endpoint"],
        query:          Annotated[dict[str, Any] | None, "Query parameters"] = None,
        method:         Annotated[HttpMethod, "HTTP method"] = HttpMethod.GET,
        request:        Annotated[str | None, "Request body"] = None,
        accept_type:    Annotated[str, "Accept header"] = "application/json",
        content_type:   Annotated[str, "Content type header"] = "application/json",
        headers:        Annotated[dict[str, str] | None, "Other headers"] = None,
        timeout:        Annotated[int, "Timeout"] = 60,
    ) -> str:
        query = query or {}
        headers = headers or {}

        print(method, endpoint, query)

        request_headers = {
            **headers,
            'Accept': accept_type,
            'Content-Type': content_type,
        }

        url = TomorrowApiConfig.base_endpoint() + endpoint.lstrip("/")

        retry_policy = TomorrowApiConfig.retry_policy()
        current_delay = retry_policy.delay_seconds

        attempt = 1

        while(True):
            try:
                if method == HttpMethod.GET:
                    result = requests.get(
                        url = url,
                        params = query,
                        headers = request_headers,
                        timeout = timeout,
                    )
                elif method == HttpMethod.POST:
                    result = requests.post(
                        url = url,
                        params = query,
                        json=request,
                        headers = request_headers,
                        timeout = timeout,
                    )
                else:
                    raise ValueError(f"Unsupported HTTP Method : {method}")

                result.raise_for_status()
                return result.text

            except requests.HTTPError as e:
                status_code = e.response.status_code if e.response is not None else None

                if (status_code in {401, 403}):
                    # API key is probably incorrect or forbidden.
                    raise

                if (status_code is None or not RestClient.is_retryable_status_code(status_code)):
                    raise

                if (attempt >= retry_policy.max_attempts):
                    # All attempts were used.
                    raise

                error_message = f"HTTP error {status_code}."

            except requests.RequestException as e:
                if (attempt >= retry_policy.max_attempts):
                    raise

                error_message = f"Request error: {e}."

            print(
                error_message +
                f" Retrying in {current_delay} seconds."
                f" Attempt {attempt}/{retry_policy.max_attempts}."
            )
                
            time.sleep(current_delay)

            if (retry_policy.exponential_slowdown):
                current_delay = min(
                    current_delay * retry_policy.slowdown_multiplier,
                    retry_policy.max_delay_seconds,
                )

            attempt += 1

    @staticmethod
    def is_retryable_status_code(status_code: int) -> bool:
        return status_code == 429 or 500 <= status_code < 600

