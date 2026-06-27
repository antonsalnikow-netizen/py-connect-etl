import os
from dataclasses import dataclass
from typing import ClassVar, TypeVar, Callable

from dotenv import load_dotenv


@dataclass(frozen=True)
class RetryPolicy:
    max_attempts: int = 10
    delay_seconds: float = 3.0
    exponential_slowdown: bool = True
    slowdown_multiplier: float = 1.5
    max_delay_seconds: float = 180.0


class TomorrowApiConfig:
    _api_key: ClassVar[str | None] = None
    _base_endpoint: ClassVar[str | None] = None
    _retry_policy: ClassVar[RetryPolicy | None] = None

    API_KEY_NAME: ClassVar[str] = 'TOMORROW_API_KEY'
    BASE_ENDPOINT_NAME: ClassVar[str] = 'BASE_ENDPOINT'

    RETRY_MAX_ATTEMPTS_NAME: ClassVar[str] = 'REST_RETRY_MAX_ATTEMPTS'
    RETRY_DELAY_SECONDS_NAME: ClassVar[str] = 'REST_RETRY_DELAY_SECONDS'
    RETRY_EXPONENTIAL_SLOWDOWN_NAME: ClassVar[str] = 'REST_RETRY_EXPONENTIAL_SLOWDOWN'
    RETRY_SLOWDOWN_MULTIPLIER: ClassVar[str] = 'REST_RETRY_SLOWDOWN_MULTIPLIER'
    RETRY_MAX_DELAY_SECONDS: ClassVar[str] = 'REST_RETRY_MAX_DELAY_SECONDS'

    @classmethod
    def api_key(cls) -> str:
        if (cls._api_key is None):
            cls._api_key = cls.load_required_param(cls.API_KEY_NAME)

        return cls._api_key

    @classmethod
    def base_endpoint(cls) -> str:
        if (cls._base_endpoint is None):
            cls._base_endpoint = cls.load_required_param(cls.BASE_ENDPOINT_NAME).rstrip('/') + '/'

        return cls._base_endpoint

    @classmethod
    def retry_policy(cls) -> RetryPolicy:
        if (cls._retry_policy is None):
            cls._retry_policy = RetryPolicy(
                max_attempts=Converter.convert(
                    cls.load_optional_param(cls.RETRY_MAX_ATTEMPTS_NAME),
                    default=RetryPolicy.max_attempts,
                    converter=int,
                ),
                delay_seconds=Converter.convert(
                    cls.load_optional_param(cls.RETRY_DELAY_SECONDS_NAME),
                    default=RetryPolicy.delay_seconds,
                    converter=float,
                ),
                exponential_slowdown=Converter.convert(
                    cls.load_optional_param(cls.RETRY_EXPONENTIAL_SLOWDOWN_NAME),
                    default=RetryPolicy.exponential_slowdown,
                    converter=Converter.parse_bool,
                ),
                slowdown_multiplier=Converter.convert(
                    cls.load_optional_param(cls.RETRY_SLOWDOWN_MULTIPLIER),
                    default=RetryPolicy.slowdown_multiplier,
                    converter=float,
                ),
                max_delay_seconds=Converter.convert(
                    cls.load_optional_param(cls.RETRY_MAX_DELAY_SECONDS),
                    default=RetryPolicy.max_delay_seconds,
                    converter=float,
                ),
            )

        return cls._retry_policy

    @classmethod
    def load_optional_param(cls, prop: str) -> str | None:
        load_dotenv()

        prop_val = os.getenv(prop)

        if (prop_val is None):
            return None

        return prop_val.strip()

    @classmethod
    def load_required_param(cls, prop: str) -> str:
        result = cls.load_optional_param(prop)

        if (result is None):
            raise RuntimeError(f'{prop} is not set in .env file')

        return result


T = TypeVar("T")

class Converter:

    @staticmethod
    def convert(
        value: str | None,
        default: T,
        converter: Callable[[str], T],
    ) -> T:
        if (value is None or value == ""):
            return default

        try:
            return converter(value)
        except ValueError as e:
            converter_name = getattr(converter, "__name__", repr(converter))
            raise RuntimeError(
                f"Cannot convert value {value!r} using {converter_name}"
            ) from e 

    @staticmethod
    def parse_bool(value: str) -> bool:
        normalized = value.strip().lower()

        if (normalized in ("true", "1", "yes", "y")):
            return True

        if (normalized in ("false", "0", "no", "n")):
            return False

        raise ValueError(f"Invalid boolean value: {value!r}")