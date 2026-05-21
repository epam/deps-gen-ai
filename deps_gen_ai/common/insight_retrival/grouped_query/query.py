import json
from dataclasses import dataclass
from typing import cast

from langchain_core.language_models import BaseChatModel
from langchain_core.messages import AIMessage, BaseMessage, HumanMessage, SystemMessage

from ...llm_response import (
    GroupedLLMResponse,
    LLMResponse,
    OpenAPIV3Schema,
    RawStructuredResponse,
)
from ...retry import retry
from ..query import Query
from ..types import ElementCode
from .grouped_response_type import GroupedStructureFactory

__all__ = ["GroupedQuery"]


@dataclass
class GroupedQuery:
    elements: dict[ElementCode, Query]

    def execute(
        self,
        llm: BaseChatModel,
        context_messages: list[BaseMessage],
        base_system_instruction: str,
    ) -> GroupedLLMResponse:
        """
        Executes first step of each query in a single LLM request to save costs for document content's retrieval.
        Then executes the remaining steps of each query separately, using the response from the first step as context.

        Args:
            llm: Specific langchain LLM model made by provider adapter.
            context_messages: Messages list containing document content (text/multimodal) and/or conversation history, to pass into first step execution.
            base_system_instruction: System instruction used for the first step execution, intermediate steps will use a different system instruction.
        """

        grouped_first_step_output: dict[ElementCode, RawStructuredResponse] = self._execute_grouped_first_step(
            llm=llm,
            context_messages=context_messages,
            base_system_instruction=base_system_instruction,
        )

        results: dict[ElementCode, LLMResponse] = {}
        for element_code, step_response in grouped_first_step_output.items():
            query = self.elements[element_code]

            if query.chain_length == 1:
                results[element_code] = LLMResponse.from_structured_output(step_response)
            else:
                results[element_code] = query.execute(
                    llm=llm,
                    context_messages=[
                        HumanMessage(f"<Previous Step Response>{step_response['raw'].content}</Previous Step Response>")
                    ],
                    base_system_instruction="",
                    start_from_step_idx=1,
                )

        return GroupedLLMResponse(elements=results)

    @property
    def response_model(self) -> OpenAPIV3Schema:
        return GroupedStructureFactory.from_queries(self.elements).compile_response_model()

    @property
    def chain_length(self) -> int:
        return max(query.chain_length for query in self.elements.values())

    def form_single_prompt(self) -> str:
        return self.form_grouped_prompt()

    def form_grouped_prompt(self) -> str:
        elements_prompts = "\n".join(
            [f"`{element_code}`: `{query.chain.prompts[0].content}`" for element_code, query in self.elements.items()],
        )

        return f"<User Request>Provide responses for each of the elements: {elements_prompts}</User Request>"

    @retry(max_attempts=5, delay=0, exceptions=(RuntimeError,))
    def _execute_grouped_first_step(
        self,
        llm: BaseChatModel,
        context_messages: list[BaseMessage],
        base_system_instruction: str,
    ) -> dict[ElementCode, RawStructuredResponse]:
        dynamic_response_model: OpenAPIV3Schema = self.response_model

        messages = [
            SystemMessage(content=base_system_instruction),
            *context_messages,
            HumanMessage(content=self.form_grouped_prompt()),
        ]

        structured_llm = llm.with_structured_output(dynamic_response_model, include_raw=True, strict=True)

        response = cast(RawStructuredResponse, structured_llm.invoke(messages))

        if response["parsing_error"] is not None:
            raise RuntimeError(f"Failed to parse structured response: {response['parsing_error']}")

        return self._parse_grouped_response(response)

    def _parse_grouped_response(
        self,
        grouped_response: RawStructuredResponse,
    ) -> dict[ElementCode, RawStructuredResponse]:
        output: dict[ElementCode, RawStructuredResponse] = {}

        for element_code in self.elements.keys():
            element_response = grouped_response["parsed"].get(
                element_code,
                "Failed to extract element using grouped extraction.",
            )

            if isinstance(element_response, dict):
                raw_message = json.dumps(element_response, indent=2)
                parsed_message = element_response
            else:
                raw_message = element_response
                parsed_message = None

            output[element_code] = RawStructuredResponse(
                raw=AIMessage(
                    content=raw_message,
                    response_metadata=grouped_response["raw"].response_metadata,
                ),
                parsed=parsed_message,
                parsing_error=None,
            )

        return output
