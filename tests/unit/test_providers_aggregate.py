from deps_gen_ai.common import ChatRequest, ErrorMessages, InsightsRetrivalConfig, Query
from deps_gen_ai.providers_aggregate import ProvidersAggregate
from deps_gen_ai.settings import Settings
from tests.factories import InsightsRetrivalRequestFactory
from tests.fakes import FakeProvider


def test_getting_supported_providers(aggregate: ProvidersAggregate, test_config: Settings) -> None:
    supported_providers = aggregate.supported_providers()

    assert [provider.code for provider in supported_providers] == [code for code in test_config.supported_providers]


def test_getting_supported_models(
    test_provider_code: str,
    aggregate_with_fake_provider: ProvidersAggregate,
    fake_llm_provider: FakeProvider,
) -> None:
    models = aggregate_with_fake_provider.models_of(test_provider_code)

    assert [model.code for model in models] == fake_llm_provider._models


def test_chat_request__provider_found_correctly__chat_request_object_built_correctly(
    aggregate_with_fake_provider: ProvidersAggregate,
    fake_llm_provider: FakeProvider,
    test_provider_code: str,
    fake__response: str,
    fake__models: list[str],
    query: Query,
) -> None:

    expected_request = ChatRequest.from_raw(
        provider=test_provider_code,
        model=fake__models[0],
        query=query,
        entity_id="entity_id",
        page_span=(1, 3),
        history={
            "completions": [{"question": "question", "response": "answer"}],
        },
    )

    response = aggregate_with_fake_provider.chat_request(
        provider=test_provider_code,
        model=expected_request.model,
        query=expected_request.query,
        entity_id=expected_request.entity_id,
        page_span=(1, 3),
        history={
            "completions": [{"question": "question", "response": "answer"}],
        },
    )

    assert response.content == fake__response
    fake_llm_provider.assert_chat_request(expected_request)


def test_chat_request__unsupported_provider__error(aggregate: ProvidersAggregate, query: Query) -> None:
    response = aggregate.chat_request(
        provider="not-found",
        model="random",
        query=query,
        entity_id="1",
    )

    assert response.content == ErrorMessages.PROVIDER_NOT_FOUND


def test_insights_retrival__unsupported_provider__error(aggregate: ProvidersAggregate, query: Query) -> None:
    elements = {"code1": query, "code2": query}
    response = aggregate.retrieve_insights(
        provider="not-found",
        model="random",
        entity_id="1",
        elements=elements,
        raw_llm_params={},
    )

    assert {code: llm_response.content for code, llm_response in response.insights.items()} == {
        code: ErrorMessages.PROVIDER_NOT_FOUND for code in elements
    }


def test_insights_retrival__provider_found_correctly__insights_request_object_built_correctly(
    aggregate_with_fake_provider: ProvidersAggregate,
    fake_llm_provider: FakeProvider,
    test_provider_code: str,
    fake__response: str,
    fake__models: list[str],
) -> None:

    expected_request = InsightsRetrivalRequestFactory(
        provider=test_provider_code,
        model=fake__models[0],
        config=InsightsRetrivalConfig(retrival_group_size=1, temperature=1),
    )

    response = aggregate_with_fake_provider.retrieve_insights(
        provider=test_provider_code,
        model=expected_request.model,
        entity_id=expected_request.context.entity_id,
        elements=expected_request.elements,
        custom_instructions=expected_request.custom_instructions,
        retrival_group_size=1,
        raw_llm_params={"temperature": 1},
    )

    assert {code: llm_response.content for code, llm_response in response.insights.items()} == {
        code: fake__response for code in expected_request.elements
    }

    fake_llm_provider.assert_insights_request(expected_request)
