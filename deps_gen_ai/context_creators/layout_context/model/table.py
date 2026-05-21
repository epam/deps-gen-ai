import json
from dataclasses import dataclass

from ..raw_layout import RawTable, RawTableCell
from .paragraph import Paragraph

__all__ = ["Table"]


@dataclass
class TableCell:
    content: str
    row_span: int
    col_span: int
    row_index: int
    col_index: int
    paragraph_id: str | None = None

    @classmethod
    def from_raw(cls, cell: RawTableCell) -> "TableCell":
        return cls(
            content=cell["content"],
            row_span=cell["rowSpan"],
            col_span=cell["columnSpan"],
            row_index=cell["rowIndex"],
            col_index=cell["columnIndex"],
            paragraph_id=cell.get("paragraphId"),
        )

    def textify(self) -> str:
        return self.content.replace("\n", " ").strip()


@dataclass
class Table:
    cells: list[TableCell]
    row_count: int
    column_count: int

    @classmethod
    def from_raw(cls, table: RawTable) -> "Table":
        return cls(
            row_count=table["rowCount"],
            column_count=table["columnCount"],
            cells=[TableCell.from_raw(cell) for cell in table["cells"]],
        )

    @property
    def associated_paragraphs(self) -> set[str]:
        return {cell.paragraph_id for cell in self.cells if cell.paragraph_id is not None}

    def textify(self) -> str:
        self._sort_cells()

        table_as_matrix = [[""] * self.column_count for _ in range(self.row_count)]
        for cell in self.cells:
            table_as_matrix[cell.row_index][cell.col_index] = cell.textify()

        return "```json\n" + json.dumps(table_as_matrix, ensure_ascii=False, indent=2) + "\n```"

    def _sort_cells(self):
        self.cells.sort(key=lambda cell: (cell.row_index, cell.col_index))
