from dataclasses import dataclass

from deps_gen_ai.common import PageSpan

from ..raw_layout import RawDocumentLayout
from .page import Page

__all__ = ["DocumentLayout"]


@dataclass
class DocumentLayout:
    pages: list[Page]

    @classmethod
    def from_raw(cls, layout: RawDocumentLayout) -> "DocumentLayout":
        return cls(pages=[Page.from_raw(raw_page) for raw_page in layout["pages"]])

    def leave_only(self, pages: PageSpan) -> None:
        self.pages = [page for page in self.pages if page.page_number in pages]

    def textify(self) -> str:
        return "\n\n".join(page.textify() for page in self.pages)
