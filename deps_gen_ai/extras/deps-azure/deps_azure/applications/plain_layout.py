from langchain_openai import AzureChatOpenAI
from openai import AzureOpenAI

from deps_gen_ai.applications import LayoutLangchainBasedApplication
from deps_gen_ai.common import LLM, LLMParams, ModelsMapper, chat_init_kwargs
from deps_gen_ai.context_creators import PlainLayoutContextCreator

from ..error_handler import handle_azure_openai_specific_errors

__all__ = ["PlainLayoutApplication"]


class PlainLayoutApplication(LayoutLangchainBasedApplication):
    def __init__(
        self,
        azure_api_key: str,
        azure_endpoint: str,
        azure_api_version: str,
        layout_cc: PlainLayoutContextCreator,
        static_models: list[LLM],
    ) -> None:
        super().__init__(layout_cc=layout_cc, static_models=static_models)

        self._api_key = azure_api_key
        self._endpoint = azure_endpoint
        self._api_version = azure_api_version
        self._api = AzureOpenAI(api_key=self._api_key, azure_endpoint=self._endpoint, api_version=self._api_version)

        self.provider_errors_handler = handle_azure_openai_specific_errors

    @classmethod
    def name(cls) -> str:
        return "plain_layout_application"

    def llm_for(self, model: str, params: LLMParams) -> AzureChatOpenAI:
        return AzureChatOpenAI(
            api_key=self._api_key,
            azure_endpoint=self._endpoint,
            api_version=self._api_version,
            model=model,
            **chat_init_kwargs(params),
        )

    def _initialize_models(self) -> ModelsMapper:
        return ModelsMapper(
            static_models=self._static_models,
            provider_models=[model.id for model in self._api.models.list()],
        )
