import csv
import json
from collections.abc import Iterable
from dataclasses import asdict, fields, is_dataclass
from datetime import date, datetime
from decimal import Decimal
from enum import Enum
from pathlib import Path
from typing import Any, Literal, cast


class FileDestinationFormat(str, Enum):
    JSONL = "jsonl"
    CSV = "csv"

FileFormat = Literal[FileDestinationFormat.JSONL, FileDestinationFormat.CSV]


class FileDestination:
    def __init__(
        self,
        file_path: str,
        file_format: FileFormat,
    ):
        self.file_path = Path(file_path)
        self.file_format = file_format

    def load(
        self,
        rows: Iterable[Any],
    ) -> None:
        self.file_path.parent.mkdir(
            parents=True,
            exist_ok=True,
        )

        if (self.file_format == FileDestinationFormat.JSONL):
            self.write_jsonl(rows)
            return

        if (self.file_format == FileDestinationFormat.CSV):
            self.write_csv(rows)
            return

        raise ValueError(f"Unsupported file format: {self.file_format!r}")

    def write_jsonl(
        self,
        rows: Iterable[Any],
    ) -> None:
        with self.file_path.open("w", encoding="utf-8") as file:
            for row in rows:
                file.write(
                    json.dumps(
                        self.to_json_value(row),
                        ensure_ascii=False,
                    )
                )
                file.write("\n")

    def write_csv(
        self,
        rows: Iterable[Any],
    ) -> None:
        flattened_rows = [
            self.flatten(row)
            for row in rows
        ]

        with self.file_path.open("w", encoding="utf-8", newline="") as file:
            if (len(flattened_rows) == 0):
                return

            writer = csv.DictWriter(
                file,
                fieldnames=self.collect_fieldnames(flattened_rows),
                extrasaction="ignore",
            )

            writer.writeheader()
            writer.writerows(flattened_rows)

    def collect_fieldnames(
        self,
        rows: list[dict[str, Any]],
    ) -> list[str]:
        result: list[str] = []

        for row in rows:
            for key in row.keys():
                if (key not in result):
                    result.append(key)

        return result

    def flatten(
        self,
        value: Any,
        prefix: str = "",
    ) -> dict[str, Any]:
        result: dict[str, Any] = {}

        if (is_dataclass(value)):
            for dto_field in fields(value):
                field_value = getattr(value, dto_field.name)

                field_name = self.join_name(
                    prefix=prefix,
                    name=dto_field.name,
                )

                result.update(
                    self.flatten(
                        value=field_value,
                        prefix=field_name,
                    )
                )

            return result

        if (isinstance(value, dict)):
            for key, item in value.items():
                field_name = self.join_name(
                    prefix=prefix,
                    name=str(key),
                )

                result.update(
                    self.flatten(
                        value=item,
                        prefix=field_name,
                    )
                )

            return result

        if (isinstance(value, list)):
            result[prefix] = json.dumps(
                self.to_json_value(value),
                ensure_ascii=False,
            )
            return result

        result[prefix] = self.to_csv_value(value)
        return result

    def join_name(
        self,
        prefix: str,
        name: str,
    ) -> str:
        if (prefix == ""):
            return name

        return f"{prefix}.{name}"

    def to_json_value(
        self,
        value: Any,
    ) -> Any:
        if (is_dataclass(value) and not isinstance(value, type)):
            return self.to_json_value(asdict(cast(Any, value)))

        if (isinstance(value, dict)):
            return {
                key: self.to_json_value(item)
                for key, item in value.items()
            }

        if (isinstance(value, list)):
            return [
                self.to_json_value(item)
                for item in value
            ]

        if (isinstance(value, tuple)):
            return [
                self.to_json_value(item)
                for item in value
            ]

        if (isinstance(value, Enum)):
            return value.value

        if (isinstance(value, Decimal)):
            return str(value)

        if (isinstance(value, datetime)):
            return value.isoformat()

        if (isinstance(value, date)):
            return value.isoformat()

        return value

    def to_csv_value(
        self,
        value: Any,
    ) -> Any:
        if (value is None):
            return ""

        if (isinstance(value, Enum)):
            return value.value

        if (isinstance(value, Decimal)):
            return str(value)

        if (isinstance(value, datetime)):
            return value.isoformat()

        if (isinstance(value, date)):
            return value.isoformat()

        return value