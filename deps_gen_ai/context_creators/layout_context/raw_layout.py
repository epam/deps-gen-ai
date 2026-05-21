from typing import TypedDict

__all__ = ["RawDocumentLayout", "RawPage", "RawElement", "RawKeyValue", "RawTable", "RawTableCell", "RawImage"]


class RawElement(TypedDict):
    id: str
    content: str


class RawTableCell(RawElement):
    paragraphId: str
    rowIndex: int
    columnIndex: int
    rowSpan: int
    columnSpan: int


class RawTable(TypedDict):
    cells: list[RawTableCell]
    rowCount: int
    columnCount: int


class RawKeyValue(TypedDict):
    key: RawElement
    value: RawElement | None


class RawImage(TypedDict):
    title: str
    description: str


class RawPage(TypedDict):
    pageNumber: int

    paragraphs: list[RawElement]
    keyValuePairs: list[RawKeyValue]
    tables: list[RawTable]
    images: list[RawImage]


class RawDocumentLayout(TypedDict):
    pages: list[RawPage]
