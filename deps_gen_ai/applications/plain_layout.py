import logging
from abc import ABC, abstractmethod

from deps_gen_ai.common import (
    LLM,
    ChatHistory,
    ContextReference,
    LLMParams,
    LLMResponse,
    QueryLike,
)
from deps_gen_ai.context_creators import PlainLayoutContextCreator
from deps_gen_ai.providers_aggregate import BaseApplication

__all__ = ["BasePlainLayoutApplication"]


class BasePlainLayoutApplication(BaseApplication[str], ABC):
    def __init__(self, layout_cc: PlainLayoutContextCreator, static_models: list[LLM]) -> None:
        super().__init__(static_models=static_models)
        self._layout_cc = layout_cc

        self._logger = logging.getLogger(self.__class__.__name__)

    def context_of(self, context: ContextReference) -> str:
        return self._layout_cc.context_of(context)

    @abstractmethod
    def _invoke(
        self,
        query: QueryLike,
        *,
        model: str,
        context: str,
        params: LLMParams,
        system_instruction: str,
        history: ChatHistory | None = None,
    ) -> LLMResponse:
        pass
