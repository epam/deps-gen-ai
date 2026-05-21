from deps_gen_ai.common import (
    LLM,
    ChatHistory,
    ContextReference,
    LLMParams,
    LLMResponse,
    ModelsMapper,
    QueryLike,
)
from deps_gen_ai.providers_aggregate import BaseApplication

__all__ = ["FakeApplication"]


class FakeApplication(BaseApplication[str]):
    def __init__(
        self,
        models: list[str],
        fake_response: str,
        static_models: list[LLM],
    ) -> None:
        self.__models = models
        self._static_models = static_models
        self._fake_response = fake_response

        self._invoke_calls = []

    @classmethod
    def name(cls) -> str:
        return "fake_application"

    def context_of(self, context: ContextReference) -> str:
        return "some-context-of-entity"

    def _initialize_models(self) -> ModelsMapper:
        return ModelsMapper(
            static_models=self._static_models,
            provider_models=self.__models,
        )

    def _invoke(
        self,
        query: QueryLike,
        *,
        model: str,
        context: str,
        params: LLMParams,
        history: ChatHistory | None = None,
        system_instruction: str | None = None,
    ) -> LLMResponse:
        self._invoke_calls.append((query, model, context, system_instruction))
        return LLMResponse(content=self._fake_response)

    def assert_invoke_called_with(
        self,
        prompt: str,
        model: str,
        context: str,
        system_instruction: str | None = None,
    ) -> None:
        assert (prompt, model, context, system_instruction) in self._invoke_calls
