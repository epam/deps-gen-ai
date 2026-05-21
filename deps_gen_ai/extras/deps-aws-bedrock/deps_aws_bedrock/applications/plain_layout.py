import boto3
from langchain_aws import ChatBedrockConverse
from langchain_core.language_models import BaseChatModel

from deps_gen_ai.applications import LayoutLangchainBasedApplication
from deps_gen_ai.common import LLM, LLMParams, ModelsMapper, chat_init_kwargs
from deps_gen_ai.context_creators import PlainLayoutContextCreator

from ..error_handler import handle_aws_bedrock_specific_errors

__all__ = ["PlainLayoutApplication"]


class PlainLayoutApplication(LayoutLangchainBasedApplication):
    def __init__(
        self,
        access_key: str,
        secret_key: str,
        region: str,
        max_tokens: int,
        layout_cc: PlainLayoutContextCreator,
        static_models: list[LLM],
    ) -> None:
        super().__init__(layout_cc=layout_cc, static_models=static_models)

        self._aws_access_key = access_key
        self._aws_secret_key = secret_key
        self._aws_region = region
        self._max_tokens = max_tokens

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

    @classmethod
    def name(cls) -> str:
        return "plain_layout_application"

    def llm_for(self, provider_model_code: str, params: LLMParams) -> BaseChatModel:
        if params.model_kwargs and "max_tokens" not in params.model_kwargs:
            params.model_kwargs["max_tokens"] = self._max_tokens

        return ChatBedrockConverse(
            model=provider_model_code,
            region_name=self._aws_region,
            **self.aws_auth_creds,
            **chat_init_kwargs(params),
        )

    def _initialize_models(self) -> ModelsMapper:
        bedrock_models_response = self._api.list_foundation_models()

        region_models = bedrock_models_response.get("modelSummaries", [])

        region_models_ids = [model["modelId"] for model in region_models]
        global_us_models_ids = [f"us.{region_model_id}" for region_model_id in region_models_ids]
        global_eu_models_ids = [f"eu.{region_model_id}" for region_model_id in region_models_ids]

        return ModelsMapper(
            static_models=self._static_models,
            provider_models=[*region_models_ids, *global_us_models_ids, *global_eu_models_ids],
        )
