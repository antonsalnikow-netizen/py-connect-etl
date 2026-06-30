from collections.abc import Iterable
from pprint import pprint
from typing import Any


class ConsoleDestination:
    def load(
        self,
        rows: Iterable[Any],
    ) -> None:
        for row in rows:
            pprint(row)
            print()