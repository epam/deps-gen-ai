from dataclasses import dataclass

from .llm_response import LLMResponse

__all__ = ["GroupedLLMResponse"]


@dataclass
class GroupedLLMResponse:
    elements: dict[str, LLMResponse]
