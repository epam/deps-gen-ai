from google import genai
from langchain_google_genai import ChatGoogleGenerativeAI

from deps_gen_ai.applications import LayoutLangchainBasedApplication
from deps_gen_ai.common import LLM, LLMParams, ModelsMapper, chat_init_kwargs
from deps_gen_ai.context_creators import PlainLayoutContextCreator

from ..error_handler import handle_google_specific_errors

__all__ = ["PlainLayoutApplication"]


class PlainLayoutApplication(LayoutLangchainBasedApplication):
    def __init__(
        self,
        api_key: str,
        layout_cc: PlainLayoutContextCreator,
        static_models: list[LLM],
    ) -> None:
        super().__init__(layout_cc=layout_cc, static_models=static_models)
        self._api_key = api_key
        self._api = genai.Client(api_key=self._api_key)

        self.provider_errors_handler = handle_google_specific_errors

    @classmethod
    def name(cls) -> str:
        return "plain_layout_application"

    def llm_for(self, provider_model_code: str, params: LLMParams) -> ChatGoogleGenerativeAI:
        return ChatGoogleGenerativeAI(
            model=provider_model_code,
            google_api_key=self._api_key,
            **chat_init_kwargs(params),
        )

    def _initialize_models(self) -> ModelsMapper:
        return ModelsMapper(
            static_models=self._static_models,
            provider_models=[model.name for model in self._api.models.list()],
        )
