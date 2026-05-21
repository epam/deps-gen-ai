from deps_gen_ai.context_creators.layout_context.model.table import Table, TableCell


def test_table__textification(test_table_model: Table) -> None:
    assert (
        test_table_model.textify()
        == '```json\n[\n  [\n    "A1",\n    "B1"\n  ],\n  [\n    "A2",\n    "B2"\n  ]\n]\n```'
    )


def test_table__textification_with_sorting() -> None:
    table = Table(
        cells=[
            TableCell(content="A2", row_span=1, col_span=1, row_index=1, col_index=0),
            TableCell(content="B1", row_span=1, col_span=1, row_index=0, col_index=1),
            TableCell(content="A1", row_span=1, col_span=1, row_index=0, col_index=0),
            TableCell(content="B2", row_span=1, col_span=1, row_index=1, col_index=1),
        ],
        row_count=2,
        column_count=2,
    )

    assert table.textify() == '```json\n[\n  [\n    "A1",\n    "B1"\n  ],\n  [\n    "A2",\n    "B2"\n  ]\n]\n```'
