from langchain_openai import ChatOpenAI
from openai import OpenAI

from deps_gen_ai.applications import LayoutLangchainBasedApplication
from deps_gen_ai.common import LLM, LLMParams, ModelsMapper, chat_init_kwargs
from deps_gen_ai.context_creators import PlainLayoutContextCreator

from ..error_handler import handle_openai_specific_errors

__all__ = ["PlainLayoutApplication"]


class PlainLayoutApplication(LayoutLangchainBasedApplication):
    def __init__(
        self,
        openai_key: str,
        layout_cc: PlainLayoutContextCreator,
        static_models: list[LLM],
    ) -> None:
        super().__init__(layout_cc=layout_cc, static_models=static_models)
        self._api_key = openai_key
        self._api = OpenAI(api_key=self._api_key)

        self.provider_errors_handler = handle_openai_specific_errors

    @classmethod
    def name(cls) -> str:
        return "plain_layout_application"

    def llm_for(self, model: str, params: LLMParams) -> ChatOpenAI:
        return ChatOpenAI(
            api_key=self._api_key,
            model=model,
            **chat_init_kwargs(params),
        )

    def _initialize_models(self) -> ModelsMapper:
        return ModelsMapper(
            static_models=self._static_models,
            provider_models=[model.id for model in self._api.models.list()],
        )
