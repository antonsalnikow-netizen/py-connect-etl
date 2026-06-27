from collections.abc import Iterable

from py_connect_etl.pipeline import Pipeline
from py_connect_etl.types import Row
from py_connect_etl.transformers.identity import IdentityTransformer

class MockSource :
    def __init__(self, mockdata):
        self.mockdata = mockdata

    def extract(self) -> Iterable[Row]:
        return self.mockdata

class MockTransform :
    def transform(self, rows: Iterable[Row]) -> Iterable[Row]:
        for row in rows:
            new_row = row.copy()
            new_row["name"] = str(row["name"]).upper()
            yield new_row

class PrintDestination :
    def load(self, rows: Iterable[Row]) -> None:
        for row in rows:
            print(row)

class MockDestination :
    def __init__(self):
        self.rows = [];

    def load(self, rows: Iterable[Row]) -> None:
        self.rows = list(rows)


def test_pipeline_extracts_transforms_and_loads_rows():
    mockdata = [
            {"id" : 1, "name" : "Alice"},
            {"id" : 2, "name" : "Bob"}
        ]

    expected = [
            {"id": 1, "name": "ALICE"},
            {"id": 2, "name": "BOB"},
        ]

    src = MockSource(mockdata)
    trans = MockTransform()
    dest = MockDestination()

    pipe = Pipeline(src, trans, dest)
    pipe.run()

    assert dest.rows == expected, f"Expected {expected}, got {dest.rows}"


def test_pipeline_with_identity_transformer_keeps_rows_unchanged():
    mockdata = [
            {"id" : 1, "name" : "Alice"},
            {"id" : 2, "name" : "Bob"}
        ]

    src = MockSource(mockdata)
    identitytransform = IdentityTransformer()
    dest = MockDestination()

    pipe = Pipeline(src, identitytransform, dest)
    pipe.run()

    assert dest.rows == mockdata, f"Expected {mockdata}, got {dest.rows}"

