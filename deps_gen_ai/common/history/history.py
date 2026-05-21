from dataclasses import dataclass
from itertools import chain

from langchain_core.chat_history import InMemoryChatMessageHistory

from ..chat_request.raw_history import RawConversationHistory
from .dtos import ChatUnit, RawGoogleChatMessage

__all__ = ["ChatHistory"]


@dataclass
class ChatHistory:
    elements: list[ChatUnit]

    @classmethod
    def from_raw(cls, raw_history: RawConversationHistory) -> "ChatHistory":
        return cls(
            elements=[
                ChatUnit(
                    question=raw_completion["question"],
                    response=raw_completion["response"],
                )
                for raw_completion in raw_history["completions"]
            ],
        )

    def as_langchain_chat_history(self) -> InMemoryChatMessageHistory:
        history = InMemoryChatMessageHistory()

        for element in self.elements:
            history.add_user_message(element.question)
            history.add_ai_message(element.response)

        return history

    def as_raw_google_chat_history(self) -> list[RawGoogleChatMessage]:
        return list(
            chain.from_iterable(
                [
                    [
                        {"role": "user", "parts": [{"text": element.question}]},
                        {"role": "model", "parts": [{"text": element.response}]},
                    ]
                    for element in self.elements
                ],
            ),
        )
