from typing import Protocol

from .raw_layout import RawDocumentLayout

__all__ = ["ILayoutLoader"]


class ILayoutLoader(Protocol):
    def load_layout(self, entity_id: str) -> RawDocumentLayout:
        ...
