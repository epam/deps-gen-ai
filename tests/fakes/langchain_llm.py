from typing import Any

from langchain_core.language_models import BaseChatModel
from langchain_core.messages import AIMessage
from pydantic import Field

__all__ = ["FakeLLM"]


class FakeLLM(BaseChatModel):
    parent_llm: BaseChatModel | None = None
    responses: list[str | dict] = Field(default_factory=lambda: ["Mock response"])
    call_count: int = Field(default=0)
    invoke_calls: list[Any] = Field(default_factory=list)

    def _generate(self, messages, stop=None, run_manager=None, **kwargs):
        # Not used in our case since we override invoke
        pass

    def invoke(self, messages, config=None, **kwargs):
        response = self.responses[min(self.call_count, len(self.responses) - 1)]

        if self.parent_llm:
            self.parent_llm.invoke_calls.append(messages)
            self.parent_llm.call_count += 1

        self.call_count += 1
        self.invoke_calls.append(messages)

        if isinstance(response, dict):
            return response

        return AIMessage(content=response)

    def with_structured_output(self, schema, include_raw=True, strict=False):
        structured_llm = FakeLLM(
            responses=self.responses,
            call_count=self.call_count,
            invoke_calls=self.invoke_calls,
            parent_llm=self,
        )

        return structured_llm

    @property
    def _llm_type(self):
        return "fake"
