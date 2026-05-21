from abc import ABC, abstractmethod
from typing import Annotated

from langchain_core.language_models import BaseChatModel
from langchain_core.messages import BaseMessage, HumanMessage

from deps_gen_ai.common import ChatHistory, LLMParams, LLMResponse, QueryLike

from .plain_layout import BasePlainLayoutApplication

__all__ = ["LayoutLangchainBasedApplication"]


class LayoutLangchainBasedApplication(BasePlainLayoutApplication, ABC):
    """
    Base class for building layout-based applications using Langchain.
    It includes the logic for building the context and forming the Langchain Request.
    """

    context_placeholder: Annotated[
        str,
        "Must contain `{context}` substring inside. "
        "This placeholder is added to message history specifying the place for Langchain to stuff DocumentLayout into.",
    ] = "<Document Context>\n{context}\n</Document Context>"

    @abstractmethod
    def llm_for(self, provider_model_code: str, params: LLMParams) -> BaseChatModel:
        pass

    def _invoke(
        self,
        query: QueryLike,
        *,
        model: str,
        context: str,
        params: LLMParams,
        system_instruction: str,
        history: ChatHistory | None = None,
    ) -> LLMResponse:
        self._logger.info(
            "Using %s `%s` model to answer the question with params: %s.",
            self.__class__.__name__,
            model,
            params,
        )
        llm = self.llm_for(model, params=params)

        return query.execute(
            llm=llm,
            context_messages=self._compose_context_messages(context, history),
            base_system_instruction=system_instruction,
        )

    def _compose_context_messages(self, context: str, history: ChatHistory | None) -> list[BaseMessage]:
        document_message = HumanMessage(self.context_placeholder.format(context=context))

        history = history.as_langchain_chat_history().messages if history else []

        return [document_message, *history]
