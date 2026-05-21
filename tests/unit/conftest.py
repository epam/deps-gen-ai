import re

import pytest

from deps_gen_ai.common import LLM, ContextType
from deps_gen_ai.containers import Containers
from deps_gen_ai.context_creators import IBlobLoader, IFileLoader, ILayoutLoader
from deps_gen_ai.providers import ProviderCode
from deps_gen_ai.providers_aggregate import BaseLLMProvider, ProvidersAggregate
from tests.fakes import (
    FakeApplication,
    FakeBlobLoader,
    FakeFileLoader,
    FakeLayoutLoader,
    FakeProvider,
)


@pytest.fixture
def fake_layout_loader(containers: Containers) -> ILayoutLoader:
    with containers.content_loaders.layout_loader.override(FakeLayoutLoader()) as loader:
        yield loader()


@pytest.fixture
def fake_blob_loader(containers: Containers) -> IBlobLoader:
    with containers.content_loaders.blob_loader.override(FakeBlobLoader()) as loader:
        yield loader()


@pytest.fixture
def fake_file_loader(containers: Containers) -> IFileLoader:
    with containers.content_loaders.file_loader.override(FakeFileLoader()) as loader:
        yield loader()


@pytest.fixture
def blob__bytes() -> bytes:
    with open("tests/data/article.pdf", "rb") as file:
        return file.read()


@pytest.fixture
def blob__first_page_only__bytes() -> bytes:
    with open("tests/data/article-first-page.pdf", "rb") as file:
        return file.read()


@pytest.fixture
def blob__three_page_only__bytes() -> bytes:
    with open("tests/data/article-first-three-pages.pdf", "rb") as file:
        return file.read()


@pytest.fixture
def test_provider_code() -> str:
    return ProviderCode.EPAM_DIAL.value


@pytest.fixture
def fake__models() -> list[str]:
    return ["model1", "model2"]


@pytest.fixture
def fake__models_objects(fake__models: list[str]) -> list[LLM]:
    return [
        LLM(
            code=model,
            name=model,
            context_type=ContextType.TEXT_BASED,
            description=model,
            vendor_code_regex=re.compile(r".*"),
        )
        for model in fake__models
    ]


@pytest.fixture
def fake__response() -> str:
    return "fake_response"


@pytest.fixture
def fake_llm_provider(fake__models: list[str], fake__response: str) -> FakeProvider:
    return FakeProvider(
        fake_response=fake__response,
        models=fake__models,
        apps=[],
    )


@pytest.fixture
def fake_application(fake__models: list[str], fake__models_objects: list[LLM], fake__response: str) -> FakeApplication:
    return FakeApplication(
        fake_response=fake__response,
        models=fake__models,
        static_models=fake__models_objects,
    )


@pytest.fixture
def aggregate_with_fake_provider(
    aggregate: ProvidersAggregate,
    test_provider_code: str,
    fake_llm_provider: BaseLLMProvider,
) -> ProvidersAggregate:
    aggregate._providers_registry[test_provider_code] = fake_llm_provider  # type: ignore
    return aggregate


@pytest.fixture
def provider_with_fake_application(
    test_provider_code: str,
    fake_application: FakeApplication,
) -> BaseLLMProvider:
    class Provider(BaseLLMProvider):
        @property
        def info(self):
            return test_provider_code

    return Provider(apps=[fake_application])
