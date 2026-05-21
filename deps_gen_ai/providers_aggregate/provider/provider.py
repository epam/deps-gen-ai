import logging
from abc import ABC, abstractmethod
from itertools import chain

from deps_gen_ai.common import (
    LLM,
    ChatRequest,
    InsightsRetrivalRequest,
    LLMResponse,
    Provider,
    RetrievedInsights,
)
from deps_gen_ai.exceptions import ModelNotFound
from deps_gen_ai.providers_aggregate.provider.application import BaseApplication

__all__ = ["BaseLLMProvider"]


class BaseLLMProvider(ABC):
    def __init__(self, apps: list[BaseApplication]) -> None:
        self._application_registry = apps

        self._logger = logging.getLogger(self.__class__.__name__)

    @classmethod
    @abstractmethod
    def info(cls) -> Provider:
        ...

    def supported_models(self) -> list[LLM]:
        try:
            return list(
                chain.from_iterable([app.supported_models() for app in self._application_registry]),
            )
        except Exception as ex:
            self._logger.error(
                f"Provider {self.info().name} are not available! Provider still active, but can't be used. "
                f"Details: `{ex}`",
                exc_info=True,
            )
            return []

    def chat_request(self, request: ChatRequest) -> LLMResponse:
        return self._application_by_model(request.model).chat_request(request)

    def retrieve_insights(self, request: InsightsRetrivalRequest) -> RetrievedInsights:
        return self._application_by_model(request.model).retrieve_insights(request)

    def _application_by_model(self, model_code: str) -> BaseApplication:
        for app in self._application_registry:
            if app.owns(model_code):
                return app

        self._logger.warning(f"Model `{model_code}` wasn't found in `{self.__class__.__name__}`")
        raise ModelNotFound(f"Model `{model_code}` is not supported by chosen provider.")
