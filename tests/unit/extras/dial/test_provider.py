import pytest
from deps_dial.provider import EPAMDialProvider

from deps_gen_ai.common import ChatRequest
from deps_gen_ai.exceptions import ModelNotFound
from tests.fakes import FakeBlobLoader
from tests.unit.extras.dial.fakes import FakeDialClient


def test_dial_provider__chat_request__text_based_model(
    dial_provider__with_fakes: EPAMDialProvider,
    fake_dial_client: FakeDialClient,
    chat_request: ChatRequest,
) -> None:
    model, vendor_model = "model1", "model1"
    model_response = "I answer something here!"
    fake_dial_client.set_response("get_models", [vendor_model])
    fake_dial_client.set_response("llm_response", model_response)
    chat_request.model = model

    response = dial_provider__with_fakes.chat_request(chat_request)

    assert model_response == response.content


def test_dial_provider__chat_request__blob_based_model(
    dial_provider__with_fakes: EPAMDialProvider,
    fake_dial_client: FakeDialClient,
    fake_blob_loader: FakeBlobLoader,
    chat_request: ChatRequest,
) -> None:
    model, vendor_model = "model1", "model1"
    model_response = "I answer something here!"
    fake_dial_client.set_response("get_models", [vendor_model])
    fake_dial_client.set_response("llm_response", model_response)
    chat_request.model = model
    fake_blob_loader.set_blob({"content": bytes(1235), "filename": "file.pdf", "content_type": "application/pdf"})

    response = dial_provider__with_fakes.chat_request(chat_request)

    assert model_response == response.content


def test_dial_provider__chat_request__unknown_model__error(
    dial_provider__with_fakes: EPAMDialProvider,
    fake_dial_client: FakeDialClient,
    chat_request: ChatRequest,
) -> None:
    fake_dial_client.set_response("get_models", ["vendor_model"])

    with pytest.raises(ModelNotFound):
        dial_provider__with_fakes.chat_request(chat_request)
