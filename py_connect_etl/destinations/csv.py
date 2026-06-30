from collections.abc import Iterable
from typing import Any

from py_connect_etl.destinations.file import FileDestination, FileDestinationFormat


class CsvDestination:
    def __init__(
        self,
        file_path: str,
    ):
        self.file_destination = FileDestination(
            file_path = file_path,
            file_format = FileDestinationFormat.CSV,
        )

    def load(
        self,
        rows: Iterable[Any],
    ) -> None:
        self.file_destination.load(rows)