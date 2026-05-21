import contextvars
import re

import pytest
from pytest_factoryboy import register

from deps_gen_ai.common import LLM, ContextType
from deps_gen_ai.containers import Containers
from deps_gen_ai.context_creators import PlainLayoutContextCreator
from deps_gen_ai.entrypoint import init_containers
from deps_gen_ai.settings import Settings
from tests.factories import (
    ChatHistoryFactory,
    ChatRequestFactory,
    ChatUnitFactory,
    QueryFactory,
    RawBlobFactory,
)

test_user = contextvars.ContextVar("test_user")


@pytest.fixture
def user() -> contextvars.ContextVar:
    return test_user


@pytest.fixture
def containers(user) -> Containers:
    return init_containers(user=user)


@pytest.fixture
def test_config() -> Settings:
    return Settings()


@pytest.fixture
def extras_folder_path() -> str:
    return "/app/deps_gen_ai/extras"


@pytest.fixture
def aggregate(containers: Containers) -> Containers:
    return containers.aggregate()


@pytest.fixture
def plain_layout_cc(containers: Containers) -> PlainLayoutContextCreator:
    with containers.context_creators.plain_layout_cc.reset():
        return containers.context_creators.plain_layout_cc()


@pytest.fixture
def plain_blob_cc(containers: Containers) -> PlainLayoutContextCreator:
    with containers.context_creators.plain_blob_cc.reset():
        return containers.context_creators.plain_blob_cc()


@pytest.fixture()
def llm_with_adjacent_vendor_code() -> tuple[LLM, str]:
    llm = LLM(
        code="llm",
        name="Language Model",
        context_type=ContextType.TEXT_BASED,
        vendor_code_regex=re.compile(r"llm-\d{4}"),
    )

    return llm, "llm-1234"


register(ChatUnitFactory)
register(ChatHistoryFactory)
register(RawBlobFactory)
register(ChatRequestFactory)
register(QueryFactory)
