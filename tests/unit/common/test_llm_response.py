import json

import pytest
from langchain_core.messages import AIMessage

from deps_gen_ai.common import STRUCTURED_OUTPUT_RESPONSE_KEY, LLMResponse
from deps_gen_ai.common.llm_response.utils import langchain_confidence_from_response


@pytest.mark.parametrize(
    "content, expected",
    [
        ("Hello, World!", "Hello, World!"),
        ("[1] Hello, [2] World!", "Hello, World!"),
        ("[1] Hello, [2] World! [3]", "Hello, World!"),
        ("[1] Hello, [2] World! [3] ", "Hello, World!"),
        ("[1] Hello, [2] World! [3] [4]", "Hello, World!"),
        ("[1] Hello, [2] World! [3] [4] ", "Hello, World!"),
        ("[1] Hello, [2] World! [3] [4] [5]", "Hello, World!"),
    ],
)
def test__clearing_references(content, expected) -> None:
    response = LLMResponse(content=content)
    response.clear_references()
    assert response.content == expected


@pytest.mark.parametrize(
    "logprobs_data,expected",
    [
        ({"content": [{"logprob": 0.0}, {"logprob": 0.0}]}, 1.0),
        ({"content": [{"logprob": -0.6931471805599453}, {"logprob": -0.6931471805599453}]}, 0.5),
        ({"content": [{"logprob": -0.345}, {"logprob": -0.245}, {"logprob": -0.7}]}, 0.6505090947233165),
        (
            {"content": [{"logprob": -0.635}, {"logprob": -0.8375}, {"logprob": -0.22}, {"logprob": -0.1}]},
            0.6388248259376471,
        ),
        # None logprobs
        (None, None),
    ],
)
def test_langchain_confidence_from_response(logprobs_data, expected):
    metadata = {"logprobs": logprobs_data} if logprobs_data is not None else {}
    response = AIMessage(content="test", response_metadata=metadata)

    result = langchain_confidence_from_response(response)

    if expected is None:
        assert result is None
    else:
        assert result == pytest.approx(expected)


@pytest.mark.parametrize(
    "content, expected",
    [
        ('{"element1": "insight1", "element2": "insight2"}', {"element1": "insight1", "element2": "insight2"}),
        (
            '```{"element1": "insight1", "element2": "insight2"}```',
            {"element1": "insight1", "element2": "insight2"},
        ),
        ('`{"element1": "insight1", "element2": "insight2"}`', {"element1": "insight1", "element2": "insight2"}),
        ('json {"element1": "insight1", "element2": "insight2"}', {"element1": "insight1", "element2": "insight2"}),
        (
            '`json{"element1": "insight1", "element2": "insight2"}`',
            {"element1": "insight1", "element2": "insight2"},
        ),
        (
            '`json["insight1", "insight2"]`',
            {"element1": "insight1", "element2": "insight2"},
        ),
        (
            '["insight1", "insight2"]',
            {"element1": "insight1", "element2": "insight2"},
        ),
        (
            "[\"{'code': 'some-data'}\", \"['insight2']\"]",
            {"element1": "{'code': 'some-data'}", "element2": "['insight2']"},
        ),
        (
            f"""
            {{
                "element1": "answer1", 
                "element2": "answer2"
            }}
            """,
            {"element1": "answer1", "element2": "answer2"},
        ),
        (
            f"""
            {{"element1": "3"}}
            """,
            {"element1": "3"},
        ),
    ],
)
def test__interpret_response_as_grouped(content: str, expected: dict) -> None:
    insights = LLMResponse(content=content).interpret_response_as_grouped(list(expected.keys()))
    assert {element_code: insight.content for element_code, insight in insights.items()} == expected


def test__interpret_response_as_grouped__array_truncated() -> None:
    response = LLMResponse(content='["insight1", "insight2"]')
    insights = response.interpret_response_as_grouped(["element1", "element2", "element3"])

    assert {element_code: insight.content for element_code, insight in insights.items()} == {
        "element1": "insight1",
        "element2": "insight2",
    }


def test__interpret_response_as_grouped_invalid_json() -> None:
    response = LLMResponse(content="Invalid JSON content")
    with pytest.raises(json.JSONDecodeError):
        response.interpret_response_as_grouped([])
