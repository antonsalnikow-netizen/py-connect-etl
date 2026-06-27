from collections.abc import Iterable
from typing import Protocol

from py_connect_etl.types import Row

class Source(Protocol):
    def extract(self) -> Iterable[Row]:
        ...

class Transform(Protocol):
    def transform(self, rows: Iterable[Row]) -> Iterable[Row]:
        ...

class Destination(Protocol):
    def load(self, rows: Iterable[Row]) -> None:
        ...

class Pipeline:
    def __init__(
        self,
        source: Source,
        transform: Transform,
        destination: Destination
    ):
        self.source = source
        self.transform = transform
        self.destination = destination

    def run(self) -> None:
        raw_rows = self.source.extract()
        transformed_rows = self.transform.transform(raw_rows)
        self.destination.load(transformed_rows)


