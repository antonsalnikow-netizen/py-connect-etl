from dataclasses import fields, is_dataclass
from datetime import datetime
from decimal import Decimal, InvalidOperation
from types import UnionType
from typing import Any, TypeVar, Union, cast, get_args, get_origin


T = TypeVar("T")


class DtoMaterializer:

    @staticmethod
    def materialize(
        dto_type: type[T],
        data: dict[str, Any],
    ) -> T:
        if (not is_dataclass(dto_type)):
            raise TypeError(f"{dto_type!r} is not a dataclass type")

        dataclass_type = cast(Any, dto_type)

        kwargs = {}

        for dto_field in fields(dto_type):
            json_name = dto_field.metadata.get("json", dto_field.name)

            raw_value = data.get(json_name)

            converted_value = DtoMaterializer.convert_by_type(
                value=raw_value,
                target_type=dto_field.type,
                field_name=json_name,
            )

            kwargs[dto_field.name] = converted_value

        return dto_type(**kwargs)

    @staticmethod
    def convert_by_type(
        value: Any,
        target_type: Any,
        field_name: str,
    ) -> Any:
        actual_type = DtoMaterializer.unwrap_optional(target_type)

        if (actual_type is Decimal):
            return DtoMaterializer.to_decimal(value, field_name)

        if (actual_type is int):
            return DtoMaterializer.to_int(value, field_name)

        if (actual_type is str):
            return DtoMaterializer.to_str(value, field_name)

        if (actual_type is datetime):
            return DtoMaterializer.to_datetime(value, field_name)

        return value

    @staticmethod
    def unwrap_optional(
        target_type: Any,
    ) -> Any:
        origin = get_origin(target_type)

        if (origin is Union or origin is UnionType):
            args = get_args(target_type)

            non_none_args = [
                arg
                for arg in args
                if (arg is not type(None))
            ]

            if (len(non_none_args) == 1):
                return non_none_args[0]

        return target_type

    @staticmethod
    def to_decimal(
        value: Any,
        field_name: str,
    ) -> Decimal | None:
        if (value is None):
            return None

        if (isinstance(value, Decimal)):
            return value

        if (isinstance(value, bool)):
            raise ValueError(
                f"Field {field_name!r} must be Decimal, not bool. "
                f"Actual value: {value!r}"
            )

        if (isinstance(value, int)):
            return Decimal(value)

        if (isinstance(value, float)):
            return Decimal(str(value))

        if (isinstance(value, str)):
            try:
                return Decimal(value)
            except InvalidOperation as e:
                raise ValueError(
                    f"Field {field_name!r} is not a valid Decimal: {value!r}"
                ) from e

        raise ValueError(
            f"Field {field_name!r} must be Decimal-compatible. "
            f"Actual value: {value!r}"
        )

    @staticmethod
    def to_int(
        value: Any,
        field_name: str,
    ) -> int | None:
        if (value is None):
            return None

        if (isinstance(value, bool)):
            raise ValueError(
                f"Field {field_name!r} must be int, not bool. "
                f"Actual value: {value!r}"
            )

        if (isinstance(value, int)):
            return value

        if (isinstance(value, Decimal)):
            if (value == value.to_integral_value()):
                return int(value)

            raise ValueError(
                f"Field {field_name!r} must be integral Decimal. "
                f"Actual value: {value!r}"
            )

        if (isinstance(value, str)):
            try:
                return int(value)
            except ValueError as e:
                raise ValueError(
                    f"Field {field_name!r} is not a valid int: {value!r}"
                ) from e

        raise ValueError(
            f"Field {field_name!r} must be int-compatible. "
            f"Actual value: {value!r}"
        )

    @staticmethod
    def to_str(
        value: Any,
        field_name: str,
    ) -> str | None:
        if (value is None):
            return None

        if (isinstance(value, str)):
            return value

        raise ValueError(
            f"Field {field_name!r} must be string. "
            f"Actual value: {value!r}"
        )

    @staticmethod
    def to_datetime(
        value: Any,
        field_name: str,
    ) -> datetime | None:
        if (value is None):
            return None

        if (isinstance(value, datetime)):
            return value

        if (isinstance(value, str)):
            try:
                return datetime.fromisoformat(
                    value.replace("Z", "+00:00")
                )
            except ValueError as e:
                raise ValueError(
                    f"Field {field_name!r} is not a valid datetime: {value!r}"
                ) from e

        raise ValueError(
            f"Field {field_name!r} must be datetime-compatible. "
            f"Actual value: {value!r}"
        )