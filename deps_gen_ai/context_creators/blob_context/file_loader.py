from typing import Protocol

from deps_gen_ai.common import RawBlob

__all__ = ["IFileLoader"]


class IFileLoader(Protocol):
    def load_file(self, filepath: str) -> RawBlob:
        ...
