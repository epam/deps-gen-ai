from dataclasses import dataclass

from ..raw_layout import RawElement

__all__ = ["Paragraph"]


@dataclass
class Paragraph:
    content: str
    paragraph_id: str

    @classmethod
    def from_raw(cls, paragraph: RawElement) -> "Paragraph":
        return cls(
            content=paragraph["content"],
            paragraph_id=paragraph["id"],
        )

    def textify(self) -> str:
        return self.content.replace("\n", " ").strip()
