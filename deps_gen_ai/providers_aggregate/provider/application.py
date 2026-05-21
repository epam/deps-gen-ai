from abc import ABC, abstractmethod
from concurrent.futures import Future, ThreadPoolExecutor, as_completed
from typing import Annotated, Callable, Generic, TypeVar, final

from deps_gen_ai.common import (
    LLM,
    AnyLLMResponse,
    ChatHistory,
    ChatRequest,
    ContextReference,
    InsightsRetrivalRequest,
    LLMParams,
    LLMResponse,
    ModelsMapper,
    QueryLike,
    RequestedInsight,
    RequestedInsightsGroup,
    RetrievedInsights,
    RetrievedInsightsBuilder,
    form_message_from_exception,
    response_from_error,
)

__all__ = ["BaseApplication"]

TContext = TypeVar("TContext")


def _empty_provider_errors_handler(exception: Exception) -> LLMResponse:
    raise exception


class BaseApplication(ABC, Generic[TContext]):
    provider_errors_handler: Annotated[
        Callable[[Exception], LLMResponse],
        "Function to handle provider-specific errors. Taking an exception as an argument and returning an LLMResponse. "
        "Unhandled exceptions must be re-raised.",
    ] = _empty_provider_errors_handler

    _models: ModelsMapper | None = None

    def __init__(self, static_models: list[LLM]) -> None:
        self._static_models = static_models

    @final
    def supported_models(self) -> list[LLM]:
        return self.models.static_models

    @final
    def owns(self, model: str) -> bool:
        return model in self.models.mapping

    @classmethod
    @abstractmethod
    def name(cls) -> str:
        ...

    @property
    @final
    def models(self) -> ModelsMapper:
        if self._models is None:
            self._models = self._initialize_models()

        return self._models

    def chat_request(self, request: ChatRequest) -> LLMResponse:
        return self.invoke(
            query=request.query,
            model=self.models.get_provider_model(request.model),
            context=self.context_of(request.context),
            params=request.llm_params,
            history=request.history,
            system_instruction=request.chat_system_instruction,
        )

    def retrieve_insights(self, request: InsightsRetrivalRequest) -> RetrievedInsights:
        document_context: TContext = self.context_of(request.context)
        model = self.models.get_provider_model(request.model)

        return self._perform_insight_retrival(
            request=request,
            model=model,
            document_context=document_context,
        )

    @response_from_error(form_response_by=form_message_from_exception)
    def invoke(
        self,
        query: QueryLike,
        *,
        model: str,
        context: TContext,
        params: LLMParams,
        system_instruction: str,
        history: ChatHistory | None = None,
    ) -> AnyLLMResponse:
        wrapped_invoke = response_from_error(form_response_by=self.provider_errors_handler)(self._invoke)

        return wrapped_invoke(
            query=query,
            model=model,
            context=context,
            params=params,
            history=history,
            system_instruction=system_instruction,
        )

    @abstractmethod
    def context_of(self, context: ContextReference) -> TContext:
        ...

    @abstractmethod
    def _invoke(
        self,
        query: QueryLike,
        *,
        model: str,
        context: TContext,
        params: LLMParams,
        system_instruction: str,
        history: ChatHistory | None = None,
    ) -> AnyLLMResponse:
        ...

    @abstractmethod
    def _initialize_models(self) -> ModelsMapper:
        ...

    def _perform_insight_retrival(
        self,
        request: InsightsRetrivalRequest,
        model: str,
        document_context: TContext,
    ) -> RetrievedInsights:
        builder = RetrievedInsightsBuilder.for_elements(set(request.elements.keys()))

        with ThreadPoolExecutor() as executor:
            futures: dict[Future, RequestedInsight | RequestedInsightsGroup] = {}

            for insight in request.iter_requested_insights():
                future = executor.submit(
                    self.invoke,
                    query=insight.form_query(),
                    model=model,
                    context=document_context,
                    system_instruction=request.form_system_prompt(),
                    params=request.llm_params,
                )

                futures[future] = insight

            for future in as_completed(futures):
                builder.record_insight(
                    insight=futures[future],
                    response=future.result(),
                )

        return builder.build()
