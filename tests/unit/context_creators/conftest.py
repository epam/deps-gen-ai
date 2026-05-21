import json

import pytest

from deps_gen_ai.context_creators.layout_context.model.table import Table, TableCell
from deps_gen_ai.context_creators.layout_context.raw_layout import RawDocumentLayout


@pytest.fixture
def test_table_model() -> Table:
    return Table(
        cells=[
            TableCell(content="A1", row_span=1, col_span=1, row_index=0, col_index=0),
            TableCell(content="B1", row_span=1, col_span=1, row_index=0, col_index=1),
            TableCell(content="A2", row_span=1, col_span=1, row_index=1, col_index=0),
            TableCell(content="B2", row_span=1, col_span=1, row_index=1, col_index=1),
        ],
        row_count=2,
        column_count=2,
    )


@pytest.fixture
def test_raw_layout() -> RawDocumentLayout:
    with open("tests/data/raw-layout.json") as json_file:
        return json.load(json_file)


@pytest.fixture
def test_complex_layout() -> RawDocumentLayout:
    with open("tests/data/gcp-layout.json") as json_file:
        return json.load(json_file)


@pytest.fixture
def test_complex_layout__textified() -> str:
    with open("tests/data/expected-gcp-layout-textified.txt") as text_file:
        return text_file.read().strip()
