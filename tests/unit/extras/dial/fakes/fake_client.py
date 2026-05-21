from typing import Any
from unittest.mock import MagicMock

from deps_gen_ai.common import Attachment, LLMParams
from tests.fakes import FakeLLM

__all__ = ["FakeDialClient"]


class FakeDialClient:
    def __init__(self, *args, **kwargs) -> None:
        self.responses = {}
        self._mocked_openai_client = MagicMock()

    def set_response(self, key: str, value: Any) -> None:
        self.responses[key] = value

    def get_models(self) -> list[str]:
        return self.responses["get_models"]

    def as_langchain_client(self, model: str, params: LLMParams) -> FakeLLM:
        return FakeLLM(responses=[self.responses["llm_response"]])

    def as_openai_client(self) -> MagicMock:
        mocked_message = MagicMock()
        mocked_message.choices[0].message.content = self.responses["llm_response"]

        self._mocked_openai_client.chat.completions.create.return_value = mocked_message

        return self._mocked_openai_client

    def attachment_of(self, filename: str) -> Attachment | None:
        return self.responses.get("attachment_of")

    def upload_file(self, entity_id: str, blob: Any) -> Attachment:
        return Attachment("fake_url", "fake_name", "fake_type")
