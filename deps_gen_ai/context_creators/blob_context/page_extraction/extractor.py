from typing import Type

from deps_gen_ai.common import PageSpan, RawBlob
from deps_gen_ai.exceptions.context_creation import PageExtractionUnsupported

from .abstract import AbstractPageExtractor
from .formats import PDFPageExtractor

__all__ = ["BlobPageExtractor"]


class BlobPageExtractor:
    extractors: list[Type[AbstractPageExtractor]] = [
        PDFPageExtractor,
    ]

    def __init__(self, contents: bytes, file_type: str) -> None:
        self._contents = contents
        self._file_type = file_type

    @classmethod
    def from_loader_response(cls, raw_blob: RawBlob) -> "BlobPageExtractor":
        return cls(raw_blob["content"], raw_blob["content_type"])

    def extract(self, pages: PageSpan) -> bytes:
        extractor = self._extractor_for(self._file_type)

        with extractor(self._contents) as ex:
            return ex.extract(pages)

    def _extractor_for(self, file_type: str) -> Type[AbstractPageExtractor]:
        for extractor in self.extractors:
            if extractor.supports(file_type):
                return extractor

        raise PageExtractionUnsupported(f"Unsupported document format: {file_type} for page extraction.")
