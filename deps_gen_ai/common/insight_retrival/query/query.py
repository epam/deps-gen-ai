from dataclasses import dataclass
from typing import Generic, cast

from langchain_core.language_models import BaseChatModel
from langchain_core.messages import AIMessage, BaseMessage, HumanMessage, SystemMessage

from ...llm_response import LLMResponse, RawStructuredResponse, TResponseModel
from ...retry import retry
from .prompt_chain import Prompt, PromptChain
from .system_message import MIDDLE_CHAIN_SYSTEM_INSTRUCTION

__all__ = ["Query"]


@dataclass
class Query(Generic[TResponseModel]):
    chain: PromptChain
    response_model: type[TResponseModel] | None = None

    @classmethod
    def from_raw(
        cls,
        prompts: list[str],
        response_model: type[TResponseModel] | None = None,
    ) -> "Query[TResponseModel]":
        chain = PromptChain(prompts=[Prompt(content=prompt) for prompt in prompts])
        return cls(chain=chain, response_model=response_model)

    def execute(
        self,
        llm: BaseChatModel,
        context_messages: list[BaseMessage],
        base_system_instruction: str,
        *,
        start_from_step_idx: int = 0,
    ) -> LLMResponse:
        """
        Executes the query as chain of prompts with last step being a structured response.

        Args:
            llm: Specific langchain LLM model made by provider adapter.
            context_messages: Messages list containing document content (text/multimodal) and/or conversation history, to pass into first step execution.
            base_system_instruction: System instruction used for the first step execution, intermediate steps will use a different system instruction.
            start_from_step_idx: Used to skip the first steps of the chain, internal usage only.
        """

        response: AIMessage | RawStructuredResponse = AIMessage("")

        for idx in range(start_from_step_idx, len(self.chain.prompts)):
            prompt = self.chain.prompts[idx]

            system_msg: str = base_system_instruction if idx == 0 else MIDDLE_CHAIN_SYSTEM_INSTRUCTION
            user_content: str = f"<User Request>{prompt.content}</User Request>"

            messages = [
                SystemMessage(content=system_msg),
                *context_messages,
                HumanMessage(content=user_content),
            ]

            response = self._execute_step(idx, messages, llm)

            context_messages = (
                [HumanMessage(f"<Previous Step Response>{response.content}</Previous Step Response>")]
                if isinstance(response, BaseMessage)
                else [HumanMessage("<empty context, this never passes into model, as it's possible on last step only>")]
            )

        return (
            LLMResponse.from_langchain_message(cast(AIMessage, response))
            if isinstance(response, BaseMessage)
            else LLMResponse.from_structured_output(cast(RawStructuredResponse, response))
        )

    @property
    def first_prompt(self) -> Prompt:
        return self.chain.prompts[0]

    @property
    def chain_length(self) -> int:
        return len(self.chain.prompts)

    def form_single_prompt(self) -> str:
        if self.chain_length != 1:
            raise ValueError("This method is only applicable for single-step queries.")

        return self.first_prompt.content

    @retry(max_attempts=3, delay=0, exceptions=(RuntimeError,))
    def _execute_step(
        self,
        step_idx: int,
        msgs: list[BaseMessage],
        llm: BaseChatModel,
    ) -> BaseMessage | RawStructuredResponse:
        if step_idx == len(self.chain.prompts) - 1 and self.response_model is not None:
            llm = llm.with_structured_output(self.response_model, include_raw=True)

        response = llm.invoke(msgs)

        if isinstance(response, dict) and response["parsing_error"] is not None:
            raise RuntimeError(f"Failed to parse structured response: {response['parsing_error']}")

        return response
