from typing import TypeAlias

from .grouped_response import GroupedLLMResponse
from .llm_response import LLMResponse

__all__ = ["AnyLLMResponse"]

AnyLLMResponse: TypeAlias = LLMResponse | GroupedLLMResponse
