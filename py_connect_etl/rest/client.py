from enum import Enum
from typing import Annotated, Any
import logging
import time

import requests

from py_connect_etl.config import TomorrowApiConfig


logger = logging.getLogger(__name__)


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
        query = {
            **(query or {}),
            "apikey": TomorrowApiConfig.api_key(),
        }

        headers = headers or {}

        request_headers = {
            **headers,
            "Accept": accept_type,
            "Content-Type": content_type,
        }

        url = TomorrowApiConfig.base_endpoint() + endpoint.lstrip("/")

        retry_policy = TomorrowApiConfig.retry_policy()
        current_delay = retry_policy.delay_seconds

        attempt = 1

        logger.debug(
            "HTTP request details: method=%s url=%s query=%s timeout=%s",
            method.value,
            url,
            RestClient.mask_sensitive_query(query),
            timeout,
        )

        while (True):
            try:
                logger.debug(
                    "HTTP request attempt %s/%s: method=%s url=%s query=%s",
                    attempt,
                    retry_policy.max_attempts,
                    method.value,
                    url,
                    RestClient.mask_sensitive_query(query),
                )

                if (method == HttpMethod.GET):
                    result = requests.get(
                        url=url,
                        params=query,
                        headers=request_headers,
                        timeout=timeout,
                    )
                elif (method == HttpMethod.POST):
                    result = requests.post(
                        url=url,
                        params=query,
                        json=request,
                        headers=request_headers,
                        timeout=timeout,
                    )
                else:
                    raise ValueError(f"Unsupported HTTP Method: {method}")

                result.raise_for_status()

                logger.info(
                    "HTTP request finished successfully: method=%s url=%s query=%s status_code=%s attempt=%s",
                    method.value,
                    url,
                    RestClient.mask_sensitive_query(query),
                    result.status_code,
                    attempt,
                )

                return result.text

            except requests.HTTPError as e:
                status_code = e.response.status_code if e.response is not None else None

                logger.warning(
                    "HTTP request failed: method=%s url=%s query=%s status_code=%s attempt=%s/%s",
                    method.value,
                    url,
                    RestClient.mask_sensitive_query(query),
                    status_code,
                    attempt,
                    retry_policy.max_attempts,
                )

                if (status_code in {401, 403}):
                    logger.error(
                        "HTTP request authorization failed: endpoint=%s status_code=%s",
                        endpoint,
                        status_code,
                    )
                    raise

                if (status_code is None or not RestClient.is_retryable_status_code(status_code)):
                    logger.error(
                        "HTTP request failed with non-retryable status: endpoint=%s status_code=%s",
                        endpoint,
                        status_code,
                    )
                    raise

                if (attempt >= retry_policy.max_attempts):
                    logger.error(
                        "HTTP request failed after all attempts: endpoint=%s status_code=%s attempts=%s",
                        endpoint,
                        status_code,
                        retry_policy.max_attempts,
                    )
                    raise

                error_message = f"HTTP error {status_code}."

            except requests.RequestException as e:
                logger.warning(
                    "HTTP request error: method=%s url=%s query=%s error=%s attempt=%s/%s",
                    method.value,
                    url,
                    RestClient.mask_sensitive_query(query),
                    e,
                    attempt,
                    retry_policy.max_attempts,
                )

                if (attempt >= retry_policy.max_attempts):
                    logger.error(
                        "HTTP request failed after all attempts: method=%s url=%s query=%s attempts=%s",
                        method.value,
                        url,
                        RestClient.mask_sensitive_query(query),
                        retry_policy.max_attempts,
                    )
                    raise

                error_message = f"Request error: {e}."

            logger.warning(
                "%s Retrying in %s seconds. Attempt %s/%s.",
                error_message,
                current_delay,
                attempt,
                retry_policy.max_attempts,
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

    @staticmethod
    def mask_sensitive_query(
        query: dict[str, Any],
    ) -> dict[str, Any]:
        result = dict(query)

        sensitive_keys = {
            "apikey",
            "api_key",
            "key",
            "token",
            "password",
            "secret",
        }

        for key in result:
            if (key.lower() in sensitive_keys):
                result[key] = "***"

        return result