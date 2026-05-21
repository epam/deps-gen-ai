from dataclasses import dataclass

from ..raw_layout import RawImage

__all__ = ["Image"]


@dataclass
class Image:
    title: str
    description: str

    @classmethod
    def from_raw(cls, pair: RawImage) -> "Image":
        return cls(title=pair["title"], description=pair["description"])

    def textify(self) -> str:
        return f"[Image]\n Title: `{self.title}`, Description: `{self.description}`"

    def can_be_textified(self) -> bool:
        return bool(self.description)
