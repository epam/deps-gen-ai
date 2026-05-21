from typing import Protocol

from deps_gen_ai.common import RawBlob

__all__ = ["IBlobLoader"]


class IBlobLoader(Protocol):
    def load_blob(self, entity_id: str) -> RawBlob:
        ...
