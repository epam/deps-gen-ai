from deps_gen_ai.context_creators.layout_context import ILayoutLoader
from deps_gen_ai.context_creators.layout_context.raw_layout import RawDocumentLayout
from deps_gen_ai.exceptions import NoDocumentLayout

from ..generic import GenericLoader
from .types import RawLayoutInfo

__all__ = ["LayoutLoader"]


def _longest_dict_item(dictionary: dict[str, list[str]]) -> tuple[str, list[str]]:
    return max(dictionary.items(), key=lambda pair: len(pair[1]))


class LayoutLoader(GenericLoader, ILayoutLoader):
    def load_layout(self, entity_id: str) -> RawDocumentLayout:
        self._logger.info(f"Fetching layout for entity: `{entity_id}`...")

        response = self._session.get(
            f"{self._base_url}/api/parsing/v1/document-layout/{entity_id}",
            timeout=self._timeout,
            params=self._get_layout_query(entity_id),
        )

        self._validate_response(response)

        return response.json()

    def _get_layout_query(self, entity_id: str) -> dict[str, str | list[str]]:
        layout_info = self._get_layout_info(entity_id)

        if not layout_info.get("parsingFeatures"):
            raise NoDocumentLayout(f"Document layout of `{entity_id}` is empty!")

        parsing_type, features = _longest_dict_item(layout_info["parsingFeatures"])

        return {
            "parsingType": parsing_type,
            "features": features,
        }

    def _get_layout_info(self, entity_id: str) -> RawLayoutInfo:
        response = self._session.get(
            f"{self._base_url}/api/parsing/v1/document-layout/{entity_id}/info",
            timeout=self._timeout,
        )

        self._validate_response(response)

        return response.json()
