from typing import TypedDict

__all__ = ["RawConversationHistory"]


class RawCompletion(TypedDict):
    question: str
    response: str


class RawConversationHistory(TypedDict):
    completions: list[RawCompletion]
