import logging

from deps_gen_ai.common import Blob, ContextReference, RawBlob

from ..interface import ICreateContext
from .file_loader import IFileLoader
from .loader import IBlobLoader
from .page_extraction import BlobPageExtractor

__all__ = ["PlainBlobContextCreator"]


class PlainBlobContextCreator(ICreateContext[Blob]):
    def __init__(self, loader: IBlobLoader, file_loader: IFileLoader) -> None:
        self._loader = loader
        self._file_loader = file_loader
        self._logger = logging.getLogger(self.__class__.__name__)

    def context_of(self, context: ContextReference) -> Blob:
        raw_blob = self._blob_from_context_ref(context)

        if context.pages is not None:
            raw_blob["content"] = BlobPageExtractor.from_loader_response(raw_blob).extract(context.pages)

        self._logger.info(
            f"Loaded blob `{raw_blob['filename']}` of type `{raw_blob['content_type']}`, "
            f"for pages: {context.pages}, document size: {len(raw_blob['content'])}.",
        )

        return Blob(
            filename=raw_blob["filename"],
            content=raw_blob["content"],
            content_type=raw_blob["content_type"],
        )

    def blob_from_path(self, filepath: str) -> Blob:
        blob = self._file_loader.load_file(filepath)

        self._logger.info(
            f"Loaded blob `{blob['filename']}` of type `{blob['content_type']}`, "
            f"from path: {filepath}, document size: {len(blob['content'])}.",
        )

        return Blob(
            filename=blob["filename"],
            content=blob["content"],
            content_type=blob["content_type"],
        )

    def _blob_from_context_ref(self, context: ContextReference) -> RawBlob:
        if context.file is not None:
            return context.file.to_raw()

        return self._loader.load_blob(context.entity_id)
