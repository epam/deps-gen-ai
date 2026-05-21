import json
from typing import Any

from google.genai.types import File as GoogleNativeFile
from google.genai.types import GenerateContentConfig
from langchain_core.messages import HumanMessage
from langchain_google_genai import ChatGoogleGenerativeAI

from deps_gen_ai.common import (
    GroupedLLMResponse,
    GroupedQuery,
    LLMParams,
    LLMResponse,
    chat_init_kwargs,
)

from ..multimodal_context import GoogleMultimodalContext

__all__ = ["GroupedQueryExecutionStrategy"]


class GroupedQueryExecutionStrategy:
    def __init__(self, *, api_client, api_key: str, model: str, params: LLMParams) -> None:
        self._api_client = api_client
        self._api_key = api_key
        self._model = model
        self._params = params

    def execute(
        self,
        query: GroupedQuery,
        documents: list[GoogleNativeFile] | GoogleMultimodalContext,
        base_system_instruction: str,
    ) -> GroupedLLMResponse:
        first_step_parsed = self._run_grouped_first_step(query, documents, base_system_instruction)

        return self._dispatch_follow_ups(query, first_step_parsed)

    def _run_grouped_first_step(
        self,
        query: GroupedQuery,
        documents: list[GoogleNativeFile] | GoogleMultimodalContext,
        base_system_instruction: str,
    ) -> dict[str, Any]:
        tag_name = "Document" if len(documents) == 1 else "Documents"
        response = self._api_client.models.generate_content(
            model=self._model,
            contents=[f"<{tag_name}>\n", *documents, f"\n</{tag_name}>\n\n", query.form_grouped_prompt()],
            config=GenerateContentConfig(
                response_mime_type="application/json" if query.response_model is not None else "text/plain",
                response_schema=query.response_model,
                system_instruction=base_system_instruction,
                **chat_init_kwargs(self._params),
            ),
        )

        first_candidate = response.candidates[0]
        text = first_candidate.content.parts[0].text

        try:
            return json.loads(text)
        except json.JSONDecodeError:
            return dict.fromkeys(query.elements.keys(), "Error parsing response")

    def _dispatch_follow_ups(self, query: GroupedQuery, first_step_parsed: dict[str, Any]) -> GroupedLLMResponse:
        results: dict[str, LLMResponse] = {}

        llm = ChatGoogleGenerativeAI(
            model=self._model,
            google_api_key=self._api_key,
            **chat_init_kwargs(self._params),
        )

        for code, element_query in query.elements.items():
            first_step_response = first_step_parsed.get(code)

            # For queies with a single prompt we already got the response from the first step
            if element_query.chain_length == 1:
                results[code] = self._track_single_step_response(first_step_response)
                continue

            # For queries with multiple prompts we need to execute the remaining steps
            previous_step_response_text = (
                json.dumps(first_step_response, indent=2)
                if isinstance(first_step_response, dict)
                else str(first_step_response or "")
            )

            results[code] = element_query.execute(
                llm=llm,
                context_messages=[
                    HumanMessage(f"<Previous Step Response>{previous_step_response_text}</Previous Step Response>"),
                ],
                base_system_instruction="",
                start_from_step_idx=1,
            )

        return GroupedLLMResponse(elements=results)

    @staticmethod
    def _track_single_step_response(first_step_response: Any) -> LLMResponse:
        if isinstance(first_step_response, dict):
            return LLMResponse(content=json.dumps(first_step_response, indent=2), parsed=first_step_response)

        return LLMResponse(content=str(first_step_response or ""))
