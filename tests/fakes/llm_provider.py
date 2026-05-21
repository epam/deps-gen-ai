import re

from deps_gen_ai.common import (
    LLM,
    ChatRequest,
    ContextType,
    InsightsRetrivalRequest,
    LLMResponse,
    Provider,
    RetrievedInsights,
    RetrievedInsightsBuilder,
)
from deps_gen_ai.providers import ProviderCode
from deps_gen_ai.providers_aggregate import BaseLLMProvider

__all__ = ["FakeProvider"]


class FakeProvider(BaseLLMProvider):
    def __init__(
        self,
        fake_response: str,
        models: list[str],
        *args,
        **kwargs,
    ) -> None:
        super().__init__(*args, **kwargs)
        self._fake_response = fake_response
        self._models = models
        self._store = {}

    @classmethod
    def info(cls) -> Provider:
        return Provider(
            code=ProviderCode.EPAM_DIAL,
            name="FakeProvider",
        )

    def supported_models(self) -> list[LLM]:
        return [
            LLM(
                code=model,
                name=model,
                context_type=ContextType.TEXT_BASED,
                vendor_code_regex=re.compile(r".*?"),
            )
            for model in self._models
        ]

    def chat_request(self, request: ChatRequest) -> LLMResponse:
        self._store["chat_request"] = request

        return LLMResponse(content=self._fake_response)

    def retrieve_insights(self, request: InsightsRetrivalRequest) -> RetrievedInsights:
        self._store["insights_request"] = request

        builder = RetrievedInsightsBuilder.for_elements(set(request.elements.keys()))

        for element in request.iter_requested_insights():
            builder.record_insight(element, LLMResponse(content=self._fake_response))

        return builder.build()

    def assert_chat_request(self, request: ChatRequest) -> None:
        assert self._store["chat_request"] == request
        self._store.pop("chat_request")

    def assert_insights_request(self, request: InsightsRetrivalRequest) -> None:
        assert self._store["insights_request"] == request
        self._store.pop("insights_request")
