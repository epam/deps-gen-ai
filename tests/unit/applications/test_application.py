import json

from deps_gen_ai.common import (
    LLM,
    ChatHistory,
    ChatRequest,
    ErrorMessages,
    InsightsRetrivalConfig,
    PageSpan,
    Query,
    RetrievedInsights,
)
from tests.factories import InsightsRetrivalRequestFactory
from tests.fakes import FakeApplication


def test_chat_request(
    fake_application: FakeApplication,
    fake__response: str,
    fake__models: list[str],
    query: Query,
) -> None:
    request = ChatRequest.from_raw(
        provider="test-provider",
        model=fake__models[0],
        query=query,
        entity_id="test-entity",
        page_span=(1, 2),
        files=["path1", "path2"],
    )

    response = fake_application.chat_request(request)

    assert response.content == fake__response


def test_insights_retrival__individual_insights(
    fake_application: FakeApplication,
    fake__response: str,
    fake__models: list[str],
) -> None:
    request = InsightsRetrivalRequestFactory(
        model=fake__models[0],
        config=InsightsRetrivalConfig(retrival_group_size=1),
    )

    response = fake_application.retrieve_insights(request)

    assert isinstance(response, RetrievedInsights)
    assert all(ins.content == fake__response for ins in response.insights.values())


def test_insights_retrival__grouped_elements__valid_json_response(fake__models_objects: list[LLM]) -> None:
    retrieved_insights = {
        "code1": "value1",
        "code2": "value2",
        "code3": "value3",
    }

    app = FakeApplication(
        models=["model1", "model2"],
        fake_response=json.dumps(retrieved_insights),
        static_models=fake__models_objects,
    )
    request = InsightsRetrivalRequestFactory(
        model="model1",
        elements={ins: f"prompt{index}" for index, ins in enumerate(retrieved_insights)},
        config=InsightsRetrivalConfig(retrival_group_size=2),
    )

    response = app.retrieve_insights(request)

    assert isinstance(response, RetrievedInsights)
    assert all(
        retrieved_insights[element_code] == llm_response.content
        for element_code, llm_response in response.insights.items()
    )


def test_insights_retrival__grouped_elements__deserialization_error(
    fake_application: FakeApplication,
    fake__models: list[str],
) -> None:
    request = InsightsRetrivalRequestFactory(
        model=fake__models[0],
        elements={"code1": "prompt1", "code2": "prompt2"},
        config=InsightsRetrivalConfig(retrival_group_size=2),
    )

    response = fake_application.retrieve_insights(request)

    assert isinstance(response, RetrievedInsights)
    assert all(ins.content == ErrorMessages.JSON_DECODE_ERROR for ins in response.insights.values())
