from dataclasses import dataclass

from ..raw_layout import RawPage
from .image import Image
from .key_value import KeyValue
from .paragraph import Paragraph
from .table import Table

__all__ = ["Page"]


@dataclass
class Page:
    page_number: int
    paragraphs: list[Paragraph]
    tables: list[Table]
    key_value_pairs: list[KeyValue]
    images: list[Image]

    _chars_per_block: int = 600

    def __post_init__(self) -> None:
        self._table_paragraphs: set[str] = {
            paragraph_id for table in self.tables for paragraph_id in table.associated_paragraphs
        }

        # We don't need to keep paragraphs that are associated with tables, they will be stringified as tables
        self.paragraphs = list(
            filter(
                lambda paragraph: paragraph.paragraph_id not in self._table_paragraphs,
                self.paragraphs,
            ),
        )

    @classmethod
    def from_raw(cls, page: RawPage) -> "Page":
        return cls(
            page_number=page["pageNumber"],
            paragraphs=[Paragraph.from_raw(raw_paragraph) for raw_paragraph in page["paragraphs"]],
            tables=[Table.from_raw(table=raw_table) for raw_table in page["tables"]],
            key_value_pairs=[KeyValue.from_raw(raw_kv) for raw_kv in page["keyValuePairs"]],
            images=[Image.from_raw(raw_img) for raw_img in page["images"]],
        )

    def textify(self) -> str:
        header = f"Page #{self.page_number} start"

        key_value_pairs = self._textify_key_value_pairs()
        images = self._textify_images()
        paragraphs = self._textify_paragraphs()
        tables = self._textify_tables()

        footer = f"Page #{self.page_number} end"

        serialized_blocks = [
            header,
            key_value_pairs,
            images,
            paragraphs,
            tables,
            footer,
        ]

        return "\n\n".join([block for block in serialized_blocks if block])

    def _textify_paragraphs(self) -> str:
        blocks: list[str] = []

        current_block: list[str] = []
        current_block_length = 0
        for paragraph in self.paragraphs:
            paragraph_text = paragraph.textify()

            if current_block_length + len(paragraph_text) > self._chars_per_block and current_block:
                blocks.append(" ".join(current_block))
                current_block, current_block_length = [], 0

            current_block.append(paragraph_text)
            current_block_length += len(paragraph_text)

        if current_block:
            blocks.append(" ".join(current_block))

        return "\n\n".join(blocks)

    def _textify_tables(self) -> str:
        return "\n\n".join(table.textify() for table in self.tables)

    def _textify_images(self) -> str:
        title = "Document Visuals:"
        images = "\n".join(img.textify() for img in self.images if img.can_be_textified())

        if not images:
            return ""

        return f"{title}\n{images}"

    def _textify_key_value_pairs(self) -> str:
        if not self.key_value_pairs:
            return ""

        extracted_entities_title = "Extracted Entities:"
        key_value_pairs = "\n".join(kv.textify() for kv in self.key_value_pairs)

        return f"{extracted_entities_title}\n{key_value_pairs}"
