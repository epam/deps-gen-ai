from deps_gen_ai.common import RawBlob
from deps_gen_ai.context_creators.blob_context import IBlobLoader

__all__ = ["FakeBlobLoader"]


class FakeBlobLoader(IBlobLoader):
    def __init__(self) -> None:
        self._raw_blob = None

    def set_blob(self, raw_blob: RawBlob) -> None:
        self._raw_blob = raw_blob

    def load_blob(self, entity_id: str) -> RawBlob:
        return self._raw_blob
