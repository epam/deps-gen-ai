from concurrent.futures import ThreadPoolExecutor, as_completed
from contextvars import copy_context

from deps_gen_ai.common import RawBlob
from deps_gen_ai.context_creators.blob_context.loader import IBlobLoader
from deps_gen_ai.exceptions import ContentLoadingFailed

from .document import DocumentLoader
from .file import SourceFileLoader

__all__ = ["BlobLoader"]


class BlobLoader(IBlobLoader):
    def __init__(self, document: DocumentLoader, file: SourceFileLoader) -> None:
        self._document = document
        self._file = file

    def load_blob(self, entity_id: str) -> RawBlob:
        with ThreadPoolExecutor() as executor:
            futures = [
                executor.submit(copy_context().run, self._document.load_blob, entity_id),
                executor.submit(copy_context().run, self._file.load_blob, entity_id),
            ]

            for future in as_completed(futures):
                try:
                    return future.result()
                except Exception:  # noqa: S110
                    pass

        raise ContentLoadingFailed(f"Failed to extract content from response for entity '{entity_id}'")
