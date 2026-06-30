from collections.abc import Iterable
from typing import Generic, TypeVar


T = TypeVar("T")

class MemoryDestination(Generic[T]):
    def __init__(self):
        self.rows: list[T] = []

    def load(
        self,
        rows: Iterable[T],
    ) -> None:
        self.rows.extend(rows)