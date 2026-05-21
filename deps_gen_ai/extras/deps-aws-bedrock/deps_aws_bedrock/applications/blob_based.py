import logging

import boto3
from langchain_aws import ChatBedrockConverse
from langchain_core.messages import BaseMessage, HumanMessage

from deps_gen_ai.common import (
    LLM,
    Blob,
    ChatHistory,
    ContextReference,
    LLMParams,
    LLMResponse,
    ModelsMapper,
    QueryLike,
    chat_init_kwargs,
)
from deps_gen_ai.context_creators import PlainBlobContextCreator
from deps_gen_ai.providers_aggregate import BaseApplication

from ..error_handler import handle_aws_bedrock_specific_errors

__all__ = ["PlainBlobApplication"]


class PlainBlobApplication(BaseApplication[Blob]):
    def __init__(
        self,
        access_key: str,
        secret_key: str,
        region: str,
        max_tokens: int,
        blob_cc: PlainBlobContextCreator,
        static_models: list[LLM],
    ) -> None:
        super().__init__(static_models=static_models)

        self._aws_access_key = access_key
        self._aws_secret_key = secret_key
        self._aws_region = region
        self._max_tokens = max_tokens

        self._blob_cc = blob_cc

        self.aws_auth_creds = {}
        if access_key and secret_key:
            self.aws_auth_creds = {
                "aws_access_key_id": access_key,
                "aws_secret_access_key": secret_key,
            }

        self._api = boto3.client(
            "bedrock",
            region_name=region,
            **self.aws_auth_creds,
        )

        self.provider_errors_handler = handle_aws_bedrock_specific_errors

        self._logger = logging.getLogger(__name__)

    @classmethod
    def name(cls) -> str:
        return "plain_blob_application"

    def context_of(self, context: ContextReference) -> Blob:
        return self._blob_cc.context_of(context)

    def _invoke(
        self,
        query: QueryLike,
        *,
        model: str,
        context: Blob,
        params: LLMParams,
        system_instruction: str,
        history: ChatHistory | None = None,
    ) -> LLMResponse:
        self._logger.info(f"Using model: `{model}` for running inference...")
        if params.model_kwargs and "max_tokens" not in params.model_kwargs:
            params.model_kwargs["max_tokens"] = self._max_tokens

        llm = ChatBedrockConverse(
            model=model,
            region_name=self._aws_region,
            **self.aws_auth_creds,
            **chat_init_kwargs(params),
        )

        return query.execute(
            llm=llm,
            context_messages=self._compose_context(history=history, file=context),
            base_system_instruction=system_instruction,
        )

    def _compose_context(
        self,
        file: Blob,
        history: ChatHistory | None,
    ) -> list[BaseMessage]:
        document = HumanMessage(
            content=[
                {"image": {"format": file.file_extension, "source": {"bytes": file.content}}},
            ],
        )

        history = history.as_langchain_chat_history().messages if history else []

        return [document, *history]

    def _initialize_models(self) -> ModelsMapper:
        bedrock_models_response = self._api.list_foundation_models()

        region_models = bedrock_models_response.get("modelSummaries", [])

        region_models_ids = [model["modelId"] for model in region_models]
        global_models_ids = [f"us.{region_model_id}" for region_model_id in region_models_ids]

        return ModelsMapper(
            static_models=self._static_models,
            provider_models=[*region_models_ids, *global_models_ids],
        )
