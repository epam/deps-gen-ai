from deps_gen_ai.common import RawBlob
from deps_gen_ai.context_creators.blob_context.loader import IBlobLoader

from ..generic import GenericLoader
from .blob_from_response import raw_blob_from_response

__all__ = ["DocumentLoader"]


class DocumentLoader(IBlobLoader, GenericLoader):
    def load_blob(self, entity_id: str) -> RawBlob:
        response = self._session.get(
            f"{self._base_url}/api/document/v1/documents/{entity_id}/files",
            timeout=self._timeout,
        )
        self._validate_response(response)

        return raw_blob_from_response(entity_id=entity_id, response=response)
