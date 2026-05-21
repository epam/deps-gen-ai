from deps_gen_ai.common import (
    ErrorMessages,
    LLMResponse,
    Query,
    RequestedInsight,
    RequestedInsightsGroup,
    RetrievedInsightsBuilder,
)


def test_record_individual_insight(query: Query):
    codes = {"element1"}
    response = LLMResponse(content="insight1")

    builder = RetrievedInsightsBuilder.for_elements(codes)
    result = builder.record_insight(RequestedInsight(code="element1", query=query), response).build()

    assert result.insights["element1"] == response


def test_record_insight_group_success(query: Query):
    codes = {"element1", "element2"}
    builder = RetrievedInsightsBuilder(codes)

    response = LLMResponse(content='{"element1": "insight1", "element2": "insight2"}', success=True)
    group = RequestedInsightsGroup(elements={"element1": query, "element2": query})

    result = builder.record_insight(group, response).build()

    assert result.insights["element1"].content == "insight1"
    assert result.insights["element2"].content == "insight2"


def test_record_insight_group__array_response__mapped_success(query: Query):
    codes = {"element1", "element2"}
    builder = RetrievedInsightsBuilder(codes)

    response = LLMResponse(content='["insight1", "insight2"]', success=True)
    group = RequestedInsightsGroup(elements={"element1": query, "element2": query})

    result = builder.record_insight(group, response).build()

    assert result.insights["element1"].content == "insight1"
    assert result.insights["element2"].content == "insight2"


def test_record_insight_group_clear_formatting_success(query: Query):
    codes = {"element1", "element2"}
    builder = RetrievedInsightsBuilder(codes)

    response = LLMResponse(content='```json{"element1": "insight1", "element2": "insight2"}```', success=True)
    group = RequestedInsightsGroup(elements={"element1": query, "element2": query})

    result = builder.record_insight(group, response).build()

    assert result.insights["element1"].content == "insight1"
    assert result.insights["element2"].content == "insight2"


def test_record_insight_group_failure(query: Query):
    codes = {"element1", "element2"}
    builder = RetrievedInsightsBuilder(codes)
    response = LLMResponse(content="error", success=False)
    group = RequestedInsightsGroup(elements={"element1": query, "element2": query})

    result = builder.record_insight(group, response).build()

    assert result.insights["element1"].content == "error"
    assert result.insights["element2"].content == "error"


def test_record_fatal_error():
    codes = {"element1", "element2"}
    builder = RetrievedInsightsBuilder.for_elements(codes)
    exception = Exception("Fatal error")

    result = builder.record_fatal_error(exception).build()

    for code in codes:
        assert result.insights[code].content == ErrorMessages.BASE_MESSAGE
