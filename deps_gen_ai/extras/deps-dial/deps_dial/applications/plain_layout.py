from langchain_core.language_models import BaseChatModel

from deps_gen_ai.applications import LayoutLangchainBasedApplication
from deps_gen_ai.common import LLM, LLMParams, ModelsMapper
from deps_gen_ai.context_creators import PlainLayoutContextCreator

from ..client import EPAMDialClient
from ..error_handler import handle_dial_specific_errors

__all__ = ["PlainLayoutApplication"]


class PlainLayoutApplication(LayoutLangchainBasedApplication):
    def __init__(
        self,
        dial_client: EPAMDialClient,
        layout_cc: PlainLayoutContextCreator,
        static_models: list[LLM],
    ) -> None:
        super().__init__(layout_cc=layout_cc, static_models=static_models)

        self._dial_client = dial_client

        self.provider_errors_handler = handle_dial_specific_errors

    @classmethod
    def name(cls) -> str:
        return "plain_layout_application"

    def llm_for(self, provider_model_code: str, params: LLMParams) -> BaseChatModel:
        return self._dial_client.as_langchain_client(model=provider_model_code, params=params)

    def _initialize_models(self) -> ModelsMapper:
        return ModelsMapper(
            static_models=self._static_models,
            provider_models=self._dial_client.get_models(),
        )
