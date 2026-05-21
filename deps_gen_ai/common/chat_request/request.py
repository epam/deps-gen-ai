from dataclasses import dataclass

from deps_gen_ai.constants import DEFAULT_TEMPERATURE

from ..context_reference import ContextReference
from ..history import ChatHistory
from ..insight_retrival import Query
from ..llm_params import LLMParams
from ..page_span import PageSpan
from .raw_history import RawConversationHistory
from .sys_prompts import CHAT_SYSTEM_PROMPT

__all__ = ["ChatRequest"]


@dataclass
class ChatRequest:
    provider: str
    model: str
    query: Query
    context: ContextReference
    history: ChatHistory | None = None

    @classmethod
    def from_raw(
        cls,
        provider: str,
        model: str,
        entity_id: str,
        query: Query,
        page_span: PageSpan | None = None,
        history: RawConversationHistory | None = None,
        files: list[str] | None = None,
    ) -> "ChatRequest":
        return cls(
            provider=provider,
            model=model,
            context=ContextReference.from_raw_params(
                entity_id=entity_id,
                pages=page_span,
                files=files,
            ),
            query=query,
            history=ChatHistory.from_raw(history) if history is not None else None,
        )

    @property
    def chat_system_instruction(self) -> str:
        return CHAT_SYSTEM_PROMPT

    @property
    def span(self) -> PageSpan:
        return self.context.pages

    @property
    def entity_id(self) -> str:
        return self.context.entity_id

    @property
    def llm_params(self) -> LLMParams:
        return LLMParams(
            temperature=DEFAULT_TEMPERATURE,
            top_p=None,
        )
