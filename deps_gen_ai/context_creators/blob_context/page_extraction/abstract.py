import io
from abc import ABC, abstractmethod
from typing import Any

from deps_gen_ai.common import PageSpan

__all__ = ["AbstractPageExtractor"]


class AbstractPageExtractor(ABC):
    def __init__(self, file_contents: bytes) -> None:
        self._bytes_stream = io.BytesIO(file_contents)

    def __enter__(self) -> "AbstractPageExtractor":
        return self

    def __exit__(self, *args: Any) -> None:
        self._bytes_stream.close()

    @abstractmethod
    def extract(self, span: PageSpan) -> bytes:
        ...

    @classmethod
    @abstractmethod
    def supports(cls, file_type: str) -> bool:
        ...
