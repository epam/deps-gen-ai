import json

from google.genai.types import File as GoogleNativeFile
from google.genai.types import GenerateContentConfig
from langchain_core.messages import HumanMessage
from langchain_google_genai import ChatGoogleGenerativeAI
from pydantic import BaseModel

from deps_gen_ai.common import LLMParams, LLMResponse, Query, chat_init_kwargs

from ..multimodal_context import GoogleMultimodalContext

__all__ = ["QueryExecutionStrategy"]


class QueryExecutionStrategy:
    def __init__(self, *, api_client, api_key: str, model: str, params: LLMParams) -> None:
        self._api_client = api_client
        self._api_key = api_key
        self._model = model
        self._params = params

    def execute(
        self,
        query: Query,
        documents: list[GoogleNativeFile] | GoogleMultimodalContext,
        base_system_instruction: str,
    ) -> LLMResponse:
        text = self._run_first_step(
            query=query,
            documents=documents,
            base_system_instruction=base_system_instruction,
        )

        # For queries with a single prompt we already got the response from the first step
        if query.chain_length == 1:
            return self._parse_single_step_response(query, text)

        # For queries with multiple prompts we need to execute the remaining steps
        return self._continue_with_langchain(query, text)

    def _run_first_step(
        self,
        *,
        query: Query,
        documents: list[GoogleNativeFile] | GoogleMultimodalContext,
        base_system_instruction: str,
    ) -> str:
        tag_name = "Document" if len(documents) == 1 else "Documents"
        response = self._api_client.models.generate_content(
            model=self._model,
            contents=[f"<{tag_name}>\n", *documents, f"\n</{tag_name}>\n\n", query.first_prompt.content],
            config=GenerateContentConfig(
                response_mime_type="application/json" if query.response_model is not None else "text/plain",
                response_schema=query.response_model,
                system_instruction=base_system_instruction,
                **chat_init_kwargs(self._params),
            ),
        )

        first_candidate = response.candidates[0]

        return first_candidate.content.parts[0].text

    def _parse_single_step_response(self, query: Query, text: str) -> LLMResponse:
        if query.response_model is None:
            return LLMResponse(content=text, parsed=None)

        if isinstance(query.response_model, type) and issubclass(query.response_model, BaseModel):
            return LLMResponse(content=text, parsed=query.response_model.model_validate_json(text))

        return LLMResponse(content=text, parsed=json.loads(text))

    def _continue_with_langchain(self, query: Query, previous_step_text: str) -> LLMResponse:
        llm = ChatGoogleGenerativeAI(
            model=self._model,
            google_api_key=self._api_key,
            **chat_init_kwargs(self._params),
        )

        return query.execute(
            llm=llm,
            context_messages=[HumanMessage(f"<Previous Step Response>{previous_step_text}</Previous Step Response>")],
            base_system_instruction="",
            start_from_step_idx=1,
        )
