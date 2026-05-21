import json
import logging

from langchain_core.messages import BaseMessage, HumanMessage

from deps_gen_ai.common import (
    LLM,
    Attachment,
    ChatHistory,
    ContextReference,
    LLMParams,
    LLMResponse,
    ModelsMapper,
    QueryLike,
    RawChatMessage,
    response_from_error,
)
from deps_gen_ai.common.response_formatters import clear_references
from deps_gen_ai.context_creators import PlainBlobContextCreator
from deps_gen_ai.providers_aggregate.provider.application import BaseApplication

from ..client import EPAMDialClient
from ..error_handler import handle_dial_specific_errors
from ..types import RawDialRagMessage

__all__ = ["PlainBlobApplication"]


class PlainBlobApplication(BaseApplication[Attachment]):
    def __init__(
        self,
        dial_client: EPAMDialClient,
        blob_cc: PlainBlobContextCreator,
        static_models: list[LLM],
    ) -> None:
        super().__init__(static_models=static_models)
        self._dial_client = dial_client
        self._blob_cc = blob_cc

        self._logger = logging.getLogger(self.__class__.__name__)

    @classmethod
    def name(cls) -> str:
        return "plain_blob_application"

    def context_of(self, context: ContextReference) -> Attachment:
        if (attachment := self._dial_client.attachment_of(context.blob_filename)) is None:
            blob = self._blob_cc.context_of(context)

            self._logger.info(
                f"Uploading file `{blob.filename}` of type `{blob.content_type}` into DIAL.",
            )

            attachment = self._dial_client.upload_file(context.blob_filename, blob)

        return attachment

    @clear_references
    @response_from_error(form_response_by=handle_dial_specific_errors)
    def _invoke(
        self,
        query: QueryLike,
        *,
        model: str,
        context: Attachment,
        params: LLMParams,
        system_instruction: str,
        history: ChatHistory | None = None,
    ) -> LLMResponse:
        self._logger.info(f"Using Dial's `{model}` model to answer the question...")

        output_is_structured = query.response_model is not None

        if model == self._dial_client.DIAL_RAG_MODEL:
            return self._perform_dial_rag_invoke(
                query=query,
                attachment=context,
                system_instruction=system_instruction,
            )

        return query.execute(
            llm=self._dial_client.as_langchain_client(model=model, params=params),
            context_messages=self._compose_context(attachment=context, history=history),
            base_system_instruction=f"{system_instruction}\nJSON" if output_is_structured else system_instruction,
        )

    def _initialize_models(self) -> ModelsMapper:
        return ModelsMapper(
            static_models=self._static_models,
            provider_models=self._dial_client.get_models(),
        )

    def _compose_context(self, attachment: Attachment, history: ChatHistory | None) -> list[BaseMessage]:
        history_messages = history.as_langchain_chat_history().messages if history is not None else []

        document_message = HumanMessage(
            content="Document Content",
            additional_kwargs=attachment.to_custom_content(),
        )

        return [document_message, *history_messages]

    def _perform_dial_rag_invoke(
        self,
        query: QueryLike,
        attachment: Attachment,
        system_instruction: str,
    ) -> LLMResponse:
        if query.chain_length != 1:
            return LLMResponse(content="Sorry, but DIAL RAG only supports single-step queries.", success=False)

        client = self._dial_client.as_openai_client()
        needs_structured_response = query.response_model is not None

        if needs_structured_response:
            response_format = (
                query.response_model
                if isinstance(query.response_model, dict)
                else query.response_model.model_json_schema()  # type: ignore
            )
            system_instruction = f"{system_instruction}\nOutput in JSON, format: {response_format}"

        messages = self._compose_dial_rag_context(
            question=query.form_single_prompt(),
            attachment=attachment,
            system_instruction=system_instruction,
        )

        response = client.chat.completions.create(
            model=self._dial_client.DIAL_RAG_MODEL,
            messages=messages,  # type: ignore
            response_format={"type": "json_object" if needs_structured_response else "text"},
        )

        return (
            LLMResponse(
                content=response.choices[0].message.content,
                parsed=json.loads(response.choices[0].message.content),
            )
            if needs_structured_response
            else LLMResponse(content=response.choices[0].message.content)
        )

    def _compose_dial_rag_context(
        self,
        question: str,
        attachment: Attachment,
        system_instruction: str,
    ) -> list[RawDialRagMessage | RawChatMessage]:
        system_message = {
            "role": "system",
            "content": system_instruction,
        }
        document_message = {
            "role": "user",
            "content": question,
            **attachment.to_custom_content(),
        }

        return [system_message, document_message]  # type: ignore
