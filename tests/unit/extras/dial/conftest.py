import pytest
from deps_dial.applications import PlainBlobApplication, PlainLayoutApplication
from deps_dial.provider import EPAMDialProvider

from deps_gen_ai.common import LLM, ChatRequest
from deps_gen_ai.context_creators import (
    IBlobLoader,
    ILayoutLoader,
    PlainBlobContextCreator,
    PlainLayoutContextCreator,
)
from deps_gen_ai.providers import ProviderCode
from tests.factories import ChatRequestFactory
from tests.unit.extras.dial.fakes import FakeDialClient


@pytest.fixture
def fake_dial_client() -> FakeDialClient:
    return FakeDialClient()


@pytest.fixture
def layout_application(
    fake_dial_client: FakeDialClient,
    fake_layout_loader: ILayoutLoader,
    plain_layout_cc: PlainLayoutContextCreator,
    fake__models_objects: list[LLM],
) -> PlainLayoutApplication:
    return PlainLayoutApplication(
        dial_client=fake_dial_client,  # type: ignore
        layout_cc=plain_layout_cc,
        static_models=fake__models_objects,
    )


@pytest.fixture
def blob_application(
    fake_dial_client: FakeDialClient,
    fake_blob_loader: IBlobLoader,
    plain_blob_cc: PlainBlobContextCreator,
    fake__models_objects: list[LLM],
) -> PlainBlobApplication:
    return PlainBlobApplication(
        dial_client=fake_dial_client,  # type: ignore
        blob_cc=plain_blob_cc,
        static_models=fake__models_objects,
    )


@pytest.fixture
def dial_provider__with_fakes(
    layout_application: PlainLayoutApplication,
    blob_application: PlainBlobApplication,
) -> EPAMDialProvider:
    return EPAMDialProvider(
        apps=[layout_application, blob_application],
    )


@pytest.fixture
def dial_chat_request() -> ChatRequest:
    return ChatRequestFactory(provider=ProviderCode.EPAM_DIAL)
