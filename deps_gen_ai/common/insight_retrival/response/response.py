from dataclasses import dataclass

from deps_gen_ai.common.llm_response import LLMResponse

from ..types import ElementCode

__all__ = ["RetrievedInsights"]


@dataclass
class RetrievedInsights:
    insights: dict[ElementCode, LLMResponse]
