import logging
from typing import Any

from deps_gen_ai.common import (
    LLM,
    ChatRequest,
    ElementCode,
    InsightsRetrivalRequest,
    LLMResponse,
    PageSpan,
    Provider,
    Query,
    RawConversationHistory,
    RetrievedInsights,
    RetrievedInsightsBuilder,
    form_message_from_exception,
    response_from_error,
)
from deps_gen_ai.exceptions import ProviderNotFound
from deps_gen_ai.providers import ProviderCode

from .provider import BaseLLMProvider

__all__ = ["ProvidersAggregate"]


class ProvidersAggregate:
    _default_grouping_factor = 1

    def __init__(self, providers: dict[ProviderCode, BaseLLMProvider]) -> None:
        self._providers_registry = providers

        self._logger = logging.getLogger(__name__)

    def supported_providers(self) -> list[Provider]:
        return [provider.info() for provider in self._providers_registry.values()]

    def models_of(self, provider: str, include_legacy: bool = False) -> list[LLM]:
        return [
            model for model in self._provider_by_code(provider).supported_models() if include_legacy or not model.legacy
        ]

    @response_from_error(form_response_by=form_message_from_exception)
    def chat_request(
        self,
        provider: str,
        model: str,
        entity_id: str,
        query: Query,
        page_span: PageSpan | None = None,
        history: RawConversationHistory | None = None,
        files: list[str] | None = None,
    ) -> LLMResponse:
        self._logger.info(
            f"User requested chat with ({provider=}, {model=}), for document: {entity_id}, for span: {page_span}",
        )

        request = ChatRequest.from_raw(
            provider=provider,
            model=model,
            entity_id=entity_id,
            query=query,
            page_span=page_span,
            history=history,
            files=files,
        )

        return self._provider_by_code(provider).chat_request(request)

    def retrieve_insights(
        self,
        provider: str,
        model: str,
        entity_id: str,
        elements: dict[ElementCode, Query],
        raw_llm_params: dict[str, Any],
        custom_instructions: str | None = None,
        retrival_group_size: int | None = None,
        page_span: PageSpan | None = None,
        files: list[str] | None = None,
    ) -> RetrievedInsights:
        self._logger.info(
            f"Retrieve insights with ({provider=}, {model=}), for `{entity_id=}` and elements: {list(elements.keys())}, "
            f"with page_span: {page_span}",
        )
        request = InsightsRetrivalRequest.from_raw_params(
            provider=provider,
            model=model,
            elements=elements,
            entity_id=entity_id,
            custom_instructions=custom_instructions,
            raw_llm_params=raw_llm_params,
            retrival_group_size=retrival_group_size or self._default_grouping_factor,
            page_span=page_span,
            files=files,
        )

        return self._perform_insights_retrival(request)

    def retrieve_file_insights(
        self,
        provider: str,
        model: str,
        filepath: str,
        file_blob: bytes,
        elements: dict[ElementCode, Query],
        raw_llm_params: dict[str, Any],
        custom_instructions: str | None = None,
        retrival_group_size: int | None = None,
        page_span: PageSpan | None = None,
        files: list[str] | None = None,
    ) -> RetrievedInsights:
        self._logger.info(
            f"Retrieve insights with ({provider=}, {model=}), for `{filepath=}` and elements: {list(elements.keys())}, "
            f"with page_span: {page_span}",
        )

        request = InsightsRetrivalRequest.from_raw_params(
            provider=provider,
            model=model,
            elements=elements,
            filepath=filepath,
            file_blob=file_blob,
            custom_instructions=custom_instructions,
            raw_llm_params=raw_llm_params,
            retrival_group_size=retrival_group_size or self._default_grouping_factor,
            page_span=page_span,
            files=files,
        )

        return self._perform_insights_retrival(request)

    def _perform_insights_retrival(self, request: InsightsRetrivalRequest) -> RetrievedInsights:
        try:
            return self._provider_by_code(request.provider).retrieve_insights(request)
        except Exception as ex:
            return RetrievedInsightsBuilder.for_elements(set(request.elements.keys())).record_fatal_error(ex).build()

    def _provider_by_code(self, code: str) -> BaseLLMProvider:
        if code not in self._providers_registry:
            raise ProviderNotFound(code)

        return self._providers_registry[ProviderCode(code)]
