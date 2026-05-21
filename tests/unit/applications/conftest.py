import pytest
from langchain_core.language_models import BaseChatModel

from deps_gen_ai.applications import LayoutLangchainBasedApplication
from deps_gen_ai.common import ChatHistory, LLMParams, LLMResponse, ModelsMapper
from deps_gen_ai.context_creators import PlainLayoutContextCreator
from tests.fakes import FakeLayoutLoader


@pytest.fixture
def test_empty_layout_langchain_based_application(
    fake_layout_loader: FakeLayoutLoader,
    plain_layout_cc: PlainLayoutContextCreator,
) -> LayoutLangchainBasedApplication:
    class EmptyLayoutLangchainBasedApplication(LayoutLangchainBasedApplication):
        def llm_for(self, provider_model_code: str, params: LLMParams) -> BaseChatModel:
            pass

        @classmethod
        def name(cls) -> str:
            return "empty"

        def _invoke(
            self,
            prompt: str,
            *,
            model: str,
            context: str,
            params: LLMParams,
            history: ChatHistory | None = None,
            system_instruction: str | None = None
        ) -> LLMResponse:
            pass

        def _initialize_models(self) -> ModelsMapper:
            pass

    return EmptyLayoutLangchainBasedApplication(layout_cc=plain_layout_cc, static_models=[])
