from unittest.mock import patch

from deps_gen_ai.common import LLM
from deps_gen_ai.entrypoint import init_containers
from deps_gen_ai.providers import ProviderCode
from tests.unit.extras.dial.fakes import FakeDialClient


@patch("deps_dial.factory.EPAMDialClient", new=FakeDialClient)
def test_dial_provider__getting_models__unknown_models(user) -> None:
    aggregate = init_containers(user).aggregate()
    fake_dial_client = aggregate._providers_registry[ProviderCode.EPAM_DIAL]._application_registry[0]._dial_client

    fake_dial_client.set_response("get_models", ["model1", "model2"])

    assert aggregate.models_of(ProviderCode.EPAM_DIAL) == []


@patch("deps_dial.factory.EPAMDialClient", new=FakeDialClient)
def test_dial_provider__getting_models__known_model(user, fake__models_objects: list[LLM]) -> None:
    aggregate = init_containers(user).aggregate()
    fake_dial_client = aggregate._providers_registry[ProviderCode.EPAM_DIAL]._application_registry[0]._dial_client

    fake_dial_client.set_response("get_models", ["gpt-4-turbo"])

    assert sorted(aggregate.models_of(ProviderCode.EPAM_DIAL, include_legacy=True), key=lambda llm: llm.code) == list(
        sorted(filter(lambda llm: "gpt-4-turbo" in llm.code, fake__models_objects), key=lambda llm: llm.code),
    )
