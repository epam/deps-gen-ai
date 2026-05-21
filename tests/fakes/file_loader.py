from deps_gen_ai.common import RawBlob
from deps_gen_ai.context_creators.blob_context import IFileLoader

__all__ = ["FakeFileLoader"]


class FakeFileLoader(IFileLoader):
    def __init__(self) -> None:
        self._raw_blob = None

    def set_file(self, raw_blob: RawBlob) -> None:
        self._raw_blob = raw_blob

    def load_file(self, filepath: str) -> RawBlob:
        return self._raw_blob
