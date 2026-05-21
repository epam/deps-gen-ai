import pytest

from deps_gen_ai.common import ChatRequest
from deps_gen_ai.exceptions import ModelNotFound
from deps_gen_ai.providers_aggregate import BaseLLMProvider
from tests.factories import ChatRequestFactory
from tests.fakes import FakeApplication


def test_providers_supported_models(
    fake__models: list[str],
    fake_application: FakeApplication,
    provider_with_fake_application: BaseLLMProvider,
) -> None:
    assert {model.code for model in provider_with_fake_application.supported_models()} == set(fake__models)


def test_providers_chat_request__non_existing_model__error(
    chat_request: ChatRequest,
    fake_application: FakeApplication,
    provider_with_fake_application: BaseLLMProvider,
) -> None:
    with pytest.raises(ModelNotFound):
        provider_with_fake_application.chat_request(chat_request)


def test_providers_chat_request__existing_model__expected_response(
    fake__models: list[str],
    fake__response: str,
    provider_with_fake_application: BaseLLMProvider,
) -> None:
    response = provider_with_fake_application.chat_request(
        ChatRequestFactory(
            model=fake__models[0],
        ),
    )

    assert response.content == fake__response
