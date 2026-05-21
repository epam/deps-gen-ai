import logging

from google import genai

from deps_gen_ai.common import (
    LLM,
    AnyLLMResponse,
    ChatHistory,
    ContextReference,
    GroupedQuery,
    LLMParams,
    ModelsMapper,
    Query,
    QueryLike,
)
from deps_gen_ai.context_creators import (
    PlainBlobContextCreator,
    PlainLayoutContextCreator,
)
from deps_gen_ai.providers_aggregate import BaseApplication

from ...error_handler import handle_google_specific_errors
from ..multimodal_context import GoogleMultimodalContext
from ..query_execution import GroupedQueryExecutionStrategy, QueryExecutionStrategy
from .file_manager import GoogleFileManager

__all__ = ["MultimodalAgenticApplication"]


class MultimodalAgenticApplication(BaseApplication[GoogleMultimodalContext]):
    def __init__(
        self,
        api_key: str,
        environment: str,
        blob_cc: PlainBlobContextCreator,
        layout_cc: PlainLayoutContextCreator,
        static_models: list[LLM],
    ) -> None:
        super().__init__(static_models=static_models)
        self.provider_errors_handler = handle_google_specific_errors

        self._api_key = api_key
        self._api = genai.Client(api_key=api_key)
        self._file_manager = GoogleFileManager(
            api_key=api_key, environment=environment, blob_cc=blob_cc, layout_cc=layout_cc
        )

        self._query_type_strategy_map: dict[
            type[QueryLike], type[QueryExecutionStrategy | GroupedQueryExecutionStrategy]
        ] = {
            Query: QueryExecutionStrategy,
            GroupedQuery: GroupedQueryExecutionStrategy,
        }

        self._logger = logging.getLogger(self.__class__.__name__)

    @classmethod
    def name(cls) -> str:
        return "multimodal_application"

    def context_of(self, context: ContextReference) -> GoogleMultimodalContext:
        return self._file_manager.context_of(context)

    def _invoke(
        self,
        query: QueryLike,
        *,
        model: str,
        context: GoogleMultimodalContext,
        params: LLMParams,
        system_instruction: str,
        history: ChatHistory | None = None,
    ) -> AnyLLMResponse:
        strategy = self._query_type_strategy_map[type(query)](
            api_client=self._api,
            api_key=self._api_key,
            model=model,
            params=params,
        )

        return strategy.execute(query, context, system_instruction)

    def _initialize_models(self) -> ModelsMapper:
        return ModelsMapper(
            static_models=self._static_models,
            provider_models=[model.name for model in self._api.models.list()],
        )
