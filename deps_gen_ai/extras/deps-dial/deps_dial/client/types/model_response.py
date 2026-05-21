from typing import Any, Optional, TypedDict

__all__ = ["ModelResponse"]


class Message(TypedDict):
    role: int
    content: str
    custom_content: Any


class Choice(TypedDict):
    index: int
    finish_reason: str
    message: Message


class Usage(TypedDict):
    prompt_tokens: int
    response_tokens: int
    total_tokens: int


class ModelResponse(TypedDict):
    id: str
    object: str
    created: int

    choices: list[Choice]

    usage: Optional[Usage]
    model: Optional[str]
    system_fingerprint: Optional[str]
