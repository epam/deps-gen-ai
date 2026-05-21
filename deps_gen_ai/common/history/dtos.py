from dataclasses import dataclass
from typing import TypedDict

__all__ = ["ChatUnit", "RawChatMessage", "RawGoogleChatMessage", "RawBedrockChatMessage"]


@dataclass
class ChatUnit:
    question: str
    response: str


class RawChatMessage(TypedDict):
    role: str
    content: str


class RawChatMessagePart(TypedDict):
    text: str


class RawGoogleChatMessage(TypedDict):
    role: str
    parts: list[RawChatMessagePart]


class RawBedrockChatMessage(TypedDict):
    role: str
    content: list[RawChatMessagePart]
